#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/17 11:16
"""
import os
import time
from uuid import uuid4

from flask import request, g
from flask_babel import lazy_gettext as gettext

from app.algorithm_development.models import WorkBench, WorkbenchTypeEnum
from app.algorithm_development.schema import WorkBenchSchema
from app.algorithm_development.workbench import (
    create_workbench_deployment,
    cancel_workbench_task,
    stop_workbench_task,
    restart_workbench_task,
    delete_workbench_task,
    get_project_workbench,
)
from app.annotation.service import listdir_nohidden
from app.blob.service import gen_download_file_url
from app.config.common import config
from app.datasets.service import get_dataset
from app.model_compress.model import (
    ModelCompressVersion,
    CompressVerCodeFrom,
    CompressStrategyEnum,
    CompressSourceTypeEnum,
    CompressTaskType,
)
from app.model_compress.schema import ModelCompressProjectSchema, ModelCompressVersionSchema
from app.model_compress.service import (
    list_model_compress,
    list_model_compress_version,
    create_model_compress_project,
    get_model_compress,
    create_model_compress_version,
    delete_model_compress_version,
    get_compress_task_pod,
    get_edit_compress_result,
    model_archived_model_repository,
    get_model_compress_detail,
    stop_compress,
    cancel_waiting_compress,
    delete_model_compress,
)
from app.model_compress.util import get_compress_version_by_id_or_ver
from app.model_repo.model_compress import list_job_pod
from app.model_repo.schema import ModelRepoVersionSchema
from app.model_repo.service import get_compress_task_containerLog
from app.monitor.monitor import pod_normal_monitor
from app.space.space import get_space_by_id
from app.scheduler.models import TaskStatusEnum, TaskTypeEnum
from app.scheduler.utils import check_resources_and_task_count, get_schedule_task_status_v2
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import ConflictException, NotFoundException, BadRequestException


def list_model_compress_view(space_id):
    """
    function: 压缩项目分页查询
    """
    name = request.args.get("name")
    compress_type = request.args.get("compress_type")
    return list_model_compress(space_id, name, compress_type, True)


def list_model_compress_version_view(space_id, model_compress_id):
    """
    列出模型压缩版本
    """
    version = request.args.get("compress_version")
    return list_model_compress_version(space_id, model_compress_id, None, version, page=True)


def list_model_compress_version_all_view(space_id, model_compress_id):
    """
    function: 列出所有模型压缩版本
    """
    status = request.args.get("status", None)
    return list_model_compress_version(space_id, model_compress_id, status, None, page=False)


def get_model_compress_detail_view(space_id, model_compress_id):
    """
    function: 列出模型项目详情
    """
    return get_model_compress_detail(space_id, model_compress_id)


def create_model_compress_project_view(space_id):
    """
    function: 创建模型压缩项目
    """
    model_compress = ModelCompressProjectSchema(exclude=("id",)).load(request.get_json())
    return create_model_compress_project(model_compress, space_id)


def create_model_compress_workbench_view(space_id, model_compress_id):
    """
    function: 创建模型压缩工作台
    """
    workbench_data, _ = WorkBenchSchema(only=["container_resource_json"]).load(request.get_json())
    cpu = workbench_data["container_resource_json"].get("cpu")
    gpu = workbench_data["container_resource_json"].get("gpu")
    memory = workbench_data["container_resource_json"].get("memory")
    check_resources_and_task_count(space_id, cpu, gpu, memory)

    compress = get_model_compress(model_compress_id, space_id)

    if get_project_workbench(compress.id):
        raise ConflictException(gettext("workbench has been created"))

    # 检查数据集
    ds = get_dataset(space_id, compress.dataset_id)
    if not ds:
        raise NotFoundException(gettext("dataset not found"))

    # 获取默认代码文件位置
    code_true_path = file_storage.join(config.COMPRESS_WORKSPACE_PATH, compress.id, "code")
    result_true_path = file_storage.join(config.COMPRESS_WORKSPACE_PATH, compress.id, "result")

    with sqlalchemy_session() as session:
        workbench = session.query(WorkBench).filter(WorkBench.project_id == model_compress_id).first()
        if not workbench:
            workbench = WorkBench(
                id=str(uuid4()),
                space_id=space_id,
                project_id=model_compress_id,
                user_id=g.user.id,
                username=g.user.username,
                framework_id=compress.model_version.ai_framework_id,
                workbench_type=WorkbenchTypeEnum.ModelRepo,
                dataset_id=compress.dataset_id,
                code_path=file_storage.path_release(code_true_path),
                dataset_path=file_storage.path_release(ds.dataset_file_path),
                result_path=file_storage.path_release(result_true_path),
                container_dataset_path=config.NOTEBOOK_DIR + "/dataset",
                container_code_path=config.NOTEBOOK_DIR + "/code",
                container_result_path=config.NOTEBOOK_DIR + "/result",
                container_resource_json=workbench_data["container_resource_json"],
                template_id=1,
            )
        file_storage.delete(code_true_path, ignore_errors=True)

        file_storage.copy_dir(
            "/usr/local/bin/static/precode/yolov5prune-5.0", code_true_path + "/" + CompressStrategyEnum.Quantization
        )
        file_storage.copy_dir(
            "/usr/local/bin/static/precode/yolov5prune-5.0", code_true_path + "/" + CompressStrategyEnum.Pruning
        )
        # 拷贝量化脚本
        file_storage.copy(
            "/nfs/dap/data/.compress/yolov5/script/dap_compress_slim.py",
            code_true_path + "/" + CompressStrategyEnum.Quantization + "/dap_compress_slim.py",
        )
        file_storage.copy_dir(
            "/usr/local/bin/static/precode/yolov5distillation-5.0",
            code_true_path + "/" + CompressStrategyEnum.Distilling,
        )
        create_workbench_deployment(workbench, compress.model_repo.model_name)
        session.add(workbench)

    return workbench


def get_compress_workbench_view(space_id, model_compress_id, workbench_id):
    """
    function: 获取压缩工作台
    """
    return get_project_workbench(model_compress_id, workbench_id)


def create_model_compress_version_view(space_id, model_compress_id):
    """
    function: 创建模型压缩项目版本
    """
    sc = ModelCompressVersionSchema(exclude=("id",)).load(request.get_json())
    compress = get_model_compress(model_compress_id, space_id)
    if not compress:
        raise NotFoundException(gettext("model compress project does exists, id: {}").format(model_compress_id))
    if compress.compress_type != CompressTaskType.Interaction:
        raise BadRequestException(
            gettext("model compress project compress type doesn't Interaction, id: {}").format(model_compress_id)
        )
    resource = sc.data["container_resource_json"]
    check_resources_and_task_count(space_id, resource.get("cpu"), resource.get("gpu"), resource.get("memory"))
    compress_ver = ModelCompressVersion(
        compress_project_id=model_compress_id,
        compress_parameter=sc.data["compress_parameter"],
        strategy=sc.data.get("strategy", CompressStrategyEnum.Distilling),
        compress_source=sc.data.get("compress_source", CompressSourceTypeEnum.CompressVer),
        compress_version=sc.data["compress_version"],
        parent_version=sc.data["parent_version"],
        parent_version_id=sc.data["parent_version_id"],
        dataset_id=compress.dataset_id,
        container_resource_json=resource,
    )

    return create_model_compress_version(compress, compress_ver)


def model_compress_workbench_action_view(space_id, model_compress_id, workbench_id):
    """
    function: 模型压缩工作台
    """
    req = request.get_json()
    status = req["status"]
    workbench = get_project_workbench(model_compress_id, workbench_id)
    if not workbench:
        raise NotFoundException(gettext("not found workbench"))
    with sqlalchemy_session() as session:
        if status == TaskStatusEnum.Cancel:
            status = cancel_workbench_task(workbench.id)
        elif status == TaskStatusEnum.Stopped:
            status = stop_workbench_task(workbench.id)
        elif status == TaskStatusEnum.Waiting:
            status = restart_workbench_task(workbench.id)
        else:
            raise BadRequestException(gettext("wrong status"))
    setattr(workbench, "workbench_status", status)
    return workbench


def delete_model_compress_workbench_view(space_id, model_compress_id, workbench_id):
    """
    function: 关闭模型压缩工作台
    """
    delete_workbench_task(workbench_id)
    return {}, 200


def get_workbench_view(space_id, model_compress_id):
    """
    function: 获取工作台详情
    """
    workbench = get_project_workbench(project_id=model_compress_id)
    return workbench, 200


def get_model_compress_version_detail_view(space_id, model_compress_id, version_id, show_status=True):
    """
    function: 获取压缩版本详情
    """
    model_compress = get_model_compress(model_compress_id, space_id)
    ver = get_compress_version_by_id_or_ver(model_compress.id, ver_id=version_id)
    if ver and model_compress.compress_type == CompressTaskType.Interaction:
        status, msg = get_schedule_task_status_v2(TaskTypeEnum.Compress, ver.id)
        if show_status:
            setattr(ver, "status", status)
        # 只处理运行中的任务
        if status == TaskStatusEnum.Running:
            setattr(ver, "running_time", int(time.time() - float(ver.start_time) if ver.start_time else 0))
        if status == TaskStatusEnum.Success:
            if ver.end_time and ver.start_time:
                setattr(ver, "running_time", float(ver.end_time) - float(ver.start_time))
    dt = get_dataset(space_id, ver.dataset_id)
    setattr(ver, "dataset_name", dt.name if dt else "")
    setattr(ver, "model_name", model_compress.source_model_name)
    return ver


def delete_model_compress_version_view(space_id, model_compress_id, version_id):
    """
    function: 删除压缩版本
    """
    model_compress = get_model_compress(model_compress_id, space_id)
    return delete_model_compress_version(model_compress, version_id)


def put_model_compress_version_status_view(space_id, model_compress_id, version):
    """
    function: 更新压缩版本状态
    """


def get_model_compress_version_pods_view(space_id, model_compress_id, version_id):
    """
    function: 获取压缩任务的pod列表
    """
    model_compress = get_model_compress(space_id=space_id, compress_id=model_compress_id)
    return get_compress_task_pod(model_compress, version_id)


def get_pod_container_log_view(space_id, compress_id, ver_id, pod_name, container_name):
    """
    function: 获取pod对应容器日志
    """
    space = get_space_by_id(space_id)
    ver = get_compress_version_by_id_or_ver(compress_id=compress_id, ver_id=ver_id)
    if not ver:
        raise NotFoundException(gettext("compress_version with id {} does not exists").format(ver_id))
    return get_compress_task_containerLog(space.name, pod_name, container_name)


def get_compress_monitor_view(space_id, model_compress_id, version_id):
    """
    function: 获取模型压缩任务监控
    """
    start = str(request.args.get("start", 0))
    end = str(request.args.get("end", 0))
    step = str(request.args.get("step", 0))
    if "0" in [start, end]:
        raise BadRequestException("end or start can not be '0'")
    if float(start) > float(end):
        raise BadRequestException("end must bigger than start")
    ver = get_compress_version_by_id_or_ver(model_compress_id, ver_id=version_id)
    pod_info = list_job_pod(ver.namespace, version_id)
    return pod_normal_monitor(pod_info, start, end, step, version_id)


def get_compress_result_download_view(space_id, model_compress_id, version_id):
    """
    function: 获取压缩任务下的文件列表
    """
    model_compress = get_model_compress(model_compress_id, space_id)
    ver = get_compress_version_by_id_or_ver(model_compress_id, ver_id=version_id)
    if ver:
        status = ""
        if model_compress.compress_type == CompressTaskType.Edit:
            status = ver.status
        elif model_compress.compress_type == CompressTaskType.Interaction:
            status, msg = get_schedule_task_status_v2(TaskTypeEnum.Compress, version_id)
        if status == TaskStatusEnum.Success:
            file_list = []
            files = file_storage.list_dir_file(ver.result_path)
            for file in files:
                file_dic = {
                    "name": file,
                    "download_url": gen_download_file_url(ver.result_path + "/" + file),
                }
                file_list.append(file_dic)
            return file_list


def get_edit_compress_result_view(space_id, model_compress_id):
    """
    function: 获取压缩结果
    """
    sc = ModelCompressVersionSchema(only=("compress_version", "result_path")).load(request.get_json())
    compress_version = sc.data["compress_version"]
    result_path = sc.data["result_path"]
    return get_edit_compress_result(space_id, model_compress_id, compress_version, result_path)


def model_archived_model_repository_view(space_id, model_compress_id, version_id):
    """
    function: 模型归档到模型仓
    """
    sc = ModelRepoVersionSchema(only=("model_version", "desc", "model_file_type")).load(request.get_json())
    model_version = sc.data["model_version"]
    desc = sc.data["desc"]
    model_file_type = sc.data["model_file_type"]
    return model_archived_model_repository(
        space_id, model_compress_id, version_id, model_version, desc, model_file_type
    )


def stop_compress_view(space_id, model_compress_id, version_id):
    """
    function: 终止压缩任务
    """
    return stop_compress(model_compress_id, version_id)


def cancel_waiting_compress_view(space_id, model_compress_id, version_id):
    """
    function: 取消排队
    """
    return cancel_waiting_compress(model_compress_id, version_id)


def delete_compress_project_view(space_id, model_compress_id):
    """
    function: 删除压缩项目
    """
    model_compress = get_model_compress(model_compress_id, space_id)
    return delete_model_compress(model_compress)
