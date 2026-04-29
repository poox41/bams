# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/10 下午3:56
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import time
import logging
import uuid
from flask_babel import lazy_gettext as gettext
from app.space.space import get_space_by_id
from flask import g

from app.utils import file_storage
from app.utils.common import PaginationHandler
from app.storage.database import sqlalchemy_session
from app.blob.service import gen_download_file_url
from app.algorithm_development.models import ProjectType, AlgorithmProject
from app.algorithm_development.service import get_algorithm_development
from app.algorithm_visualize.utils import delete_canvas
from app.scheduler.models import TaskStatusEnum, TaskTypeEnum
from app.scheduler.utils import (
    create_schedule_task,
    check_resources_and_task_count,
    get_all_task,
    get_schedule_task_status_v2,
    cancel_schedule_task_status,
    stop_schedule_task_status,
    delete_schedule_task_status,
)
from app.scheduler.callback_fun_register import register_callback
from app.k8s_client.k8s_client import get_pod_log
from app.utils.api_exception import ConflictException, NotFoundException, ForbiddenException

from app.trains_dev.models import TrainDevModel
from app.trains_dev.utils import convert_train2job_data, get_train_result_json

LOG = logging.getLogger(__name__)


def list_trains(space_id, user_id, keyword, project_type=None):
    """
    获取该租户空间下当前用户所有训练任务
    """
    with sqlalchemy_session() as session:
        trains = session.query(TrainDevModel).filter(TrainDevModel.space_id == space_id)
        if keyword:
            trains = trains.filter(TrainDevModel.name.ilike("%{}%".format(keyword.replace("%", "\%"))))
        if project_type:
            trains = trains.join(AlgorithmProject, AlgorithmProject.id == TrainDevModel.algorithm_id).filter(
                AlgorithmProject.project_type == project_type
            )
        trains = trains.order_by(TrainDevModel.created_at.desc())

        records = PaginationHandler(trains)
        if records:
            for record in records.data:
                status, msg = get_schedule_task_status_v2(TaskTypeEnum.Train, record.id)
                setattr(record, "running_status", status)
                if status == TaskStatusEnum.Failed:
                    setattr(record, "train_msg", msg)

    return records


def list_trains_all(space_id, keyword):
    """
    获取该租户空间下所有训练成功的任务
    """
    with sqlalchemy_session() as session:
        success_task = get_all_task(space_id, TaskTypeEnum.Train, TaskStatusEnum.Success)
        success_ids = [i["task_id"] for i in success_task]
        trains = session.query(TrainDevModel).filter(
            TrainDevModel.id.in_(success_ids), TrainDevModel.space_id == space_id
        )
        if keyword:
            trains = trains.filter(TrainDevModel.name.ilike("%{}%".format(keyword.replace("%", "\%"))))
        trains = trains.order_by(TrainDevModel.created_at.desc()).all()

    return trains


def check_train_exists_by_name(space_id, algorithm_id, name):
    """
    function: 验证训练任务是否存在
    rules:
        1. 同一租户下 一个算法项目只能存在一个训练任务
        2. 若为Notebook算法项目, 同一算法版本只能存在一个训练任务
        3. 训练任务名字不能重复
    """
    with sqlalchemy_session() as session:
        # TODO 根据算法项目类型分别进行处理
        train = (
            session.query(TrainDevModel).filter(TrainDevModel.name == name, TrainDevModel.space_id == space_id).first()
        )
        return True if train else False


def create_train(space_id, train_data):
    """
    function: 创建训练
    :param space_id: 租户ID
    :param train_data: 训练数据
    """
    with sqlalchemy_session() as session:
        name = train_data.get("name")
        if not name:
            raise ConflictException(gettext("trains with name {} can't be null").format(name))
        if check_train_exists_by_name(space_id, train_data.get("algorithm_id"), name):
            raise ConflictException(gettext(" trains with name {} already exists ").format(name))

        train_id = str(uuid.uuid4())
        train = TrainDevModel(
            id=train_id,
            name=train_data.get("name"),
            space_id=space_id,
            user_id=train_data.get("user_id"),
            username=train_data.get("username"),
            # running_status=TaskStatusEnum.Ready,  # 运行状态默认为等待创建
            running_time="0",
            end_time="",
            dataset_file_path=train_data.get("dataset_file_path"),
            run_command=train_data.get("run_command"),
            algorithm_version_id=train_data.get("algorithm_version_id"),
            dataset_id=train_data.get("dataset_id"),
            framework_id=train_data.get("framework_id"),
            algorithm_id=train_data.get("algorithm_id"),
            description=train_data.get("description"),
        )
        session.add(train)
        # 提前创建好code目录
        algorithm_project = get_algorithm_development(train.algorithm_id, space_id=space_id)
        if algorithm_project.project_type in [ProjectType.NoteBook, ProjectType.Task]:
            source_code_path = get_source_code_path(train)
            code_file_path = f"/workspace/train/{train_id}/code"
            file_storage.delete(code_file_path, ignore_errors=True)
            file_storage.copy_dir(source_code_path, code_file_path)
        return {}, 201


def get_source_code_path(train):
    source_code_path = ""
    if train.algorithm.project_type == ProjectType.NoteBook:
        # 根据算法版本号去选择代码
        source_code_path = train.algorithm_version.code_dir
    elif train.algorithm.project_type == ProjectType.Task:
        source_code_path = train.algorithm.code_dir
    return source_code_path


def config_train(space_id, train_id, config_data):
    """
    function: 配置并启动训练任务资源
    """
    # 检查当前训练任务的状态:
    train = get_train(train_id, space_id=space_id)
    # 只有在等待创建状态的任务才可以进行配置
    if train.running_status != "READY":
        raise ForbiddenException(gettext("the train of this status is not allowed config"))

    # 根据租户id获取租户剩余可用任务数做限制
    check_resources_and_task_count(space_id, config_data.get("cpu"), config_data.get("gpu"), config_data.get("memory"))
    # 将当前配置信息与当前训练进行关联,并入库
    with sqlalchemy_session() as session:
        code_file_path = f"/workspace/train/{train_id}/code"
        # 根据不同的项目类型分别进行处理
        if train.algorithm.project_type == ProjectType.Visualization:
            # 可视化类型的算法项目暂不需要处理代码目录
            pass
        elif train.algorithm.project_type in [ProjectType.NoteBook, ProjectType.Task]:
            train.code_file_path = file_storage.path_release(code_file_path)

        output_result_path = f"/workspace/train/{train_id}/result"
        if not file_storage.exists(output_result_path):
            file_storage.makedirs(output_result_path, ignore_errors=True)
        dataset_path = train.dataset.dataset_file_path

        train.output_result_path = file_storage.path_release(output_result_path)
        train.dataset_file_path = dataset_path
        train.container_resource_json = config_data
        session.add(train)
        session.commit()

    # 配置完成后自动启动训练任务
    start_train(space_id, train)
    return {}, 200


def start_train(space_id, train):
    """
    function: 启动训练任务
    """
    # 将trains中的数据转换成调度服务所需要的json
    job_data = convert_train2job_data(train)
    # 训练创建后要同步调动底层创建资源去执行任务
    create_schedule_task(TaskTypeEnum.Train, job_data, train.name)


def get_train(train_id, space_id="", show_status=True, show_file=True):
    """
    function: 获取单个任务数据详情
    show_status: 是否展示状态
    show_file: 是否展示结果文件
    """
    with sqlalchemy_session() as session:
        train = session.query(TrainDevModel).filter(TrainDevModel.id == train_id)
        if space_id:
            train = train.filter(TrainDevModel.space_id == space_id)
        train = train.first()
        if train:
            status, msg = get_schedule_task_status_v2(TaskTypeEnum.Train, train_id)
            if show_status:
                setattr(train, "running_status", status)
                setattr(train, "train_msg", msg)
        else:
            return None

        # TODO 后续提出这一部分来，单独一个接口
        # 对训练成功的任务提供模型文件下载
        if status == TaskStatusEnum.Success and show_file:
            file_list = []
            files = file_storage.list_dir_file(train.output_result_path)
            for file in files:
                file_dic = {
                    "name": file,
                    "download_url": gen_download_file_url(train.output_result_path + "/" + file),
                }
                file_list.append(file_dic)
            setattr(train, "downloads", file_list)
        return train


def delete_train(space_id, train_id):
    """
    删除训练任务
    """
    with sqlalchemy_session() as session:
        train = get_train(train_id, space_id=space_id)
        # 同步删除关联的可视化画布
        if train.canvas_id:
            delete_canvas(
                canvas_id=train.canvas_id, space_id=space_id, algorithm_id=train.algorithm_id, from_train=True
            )

        # 删除该训练任务
        delete_schedule_task_status(train.id)
        file_storage.delete(f"/workspace/train/{train_id}", ignore_errors=True)
        train.delete()
        session.add(train)
        return True


def stop_train(space_id, train_id):
    """
    终止资源任务
    """
    train = get_train(train_id, space_id=space_id)
    if not train:
        raise NotFoundException(gettext("trains with id {} does not exists").format(train_id))
    # 与调度服务交换数据
    stop_schedule_task_status(train_id)
    return {}, 200


def cancel_waiting_train(space_id, train_id):
    """
    取消排队中的任务
    """
    train = get_train(train_id, space_id=space_id)
    if not train:
        raise NotFoundException(gettext("trains with id {} does not exists").format(train_id))
    # 与调度服务交换数据
    cancel_schedule_task_status(train_id)
    return {}, 200


def get_pods_container_logs(namespace, pod_name, container_name):
    container_log = get_pod_log(namespace=namespace, pod_name=pod_name, container_name=container_name, log_count=10000)

    return {"container_logs": container_log, "container_name": container_name}


@register_callback(TaskTypeEnum.Train, TaskStatusEnum.Success)
def success_task_callback(task_id, task_status):
    """
    训练任务成功回调函数
    """
    # TODO 需要兼容在回调失败的情况
    with sqlalchemy_session() as session:
        train = session.query(TrainDevModel).filter(TrainDevModel.id == task_id).first()
        if not train:
            return
        # 设置g.space
        g.space = get_space_by_id(train.space_id)
        # 获取模型精确率, 准确率
        train.model_precision, train.model_accuracy = get_train_result_json(train.output_result_path)

        # 更新结束时间, 训练时长
        train.end_time = str(time.time())
        train.running_time = int(time.time() - float(train.start_time) if train.start_time else train.created_at)

        # 更新训练记录状态
        session.add(train)


@register_callback(TaskTypeEnum.Train, TaskStatusEnum.Running)
def success_task_callback(task_id, task_status):
    """
    开始训练状态回调
    """
    with sqlalchemy_session() as session:
        train = get_train(task_id)
        # TODO 有可能跳过RUNNING阶段，暂时先这么处理，后面调度服务支持
        if not train.start_time:
            # 更新开始时间
            train.start_time = str(time.time())
        session.add(train)


@register_callback(TaskTypeEnum.Train, TaskStatusEnum.Creating)
def success_task_callback(task_id, task_status):
    """
    开始训练状态回调
    """
    with sqlalchemy_session() as session:
        train = get_train(task_id)

        # 更新开始时间
        train.start_time = str(time.time())
        session.add(train)
