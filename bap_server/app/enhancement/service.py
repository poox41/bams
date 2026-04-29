import json
import logging
import os
import time

from flask_babel import lazy_gettext as gettext

from app.config.common import config
from app.dataspace.models import DataWorkSpaceModel
from app.dataspace.service import list_data_workspace_file
from app.enhancement.models import EnhancementPictureModel, EnhancementTaskModel
from app.enhancement.utils import gen_enhancement_file_detail
from app.scheduler.callback_fun_register import register_callback
from app.scheduler.models import TaskTypeEnum, TaskStatusEnum
from app.scheduler.utils import (
    create_schedule_task,
    cancel_schedule_task_status,
    stop_schedule_task_status,
    restart_schedule_task_status,
    delete_schedule_task_status,
    get_schedule_task_status_v2,
)
from app.storage.database import sqlalchemy_session
from app.trains_dev.models import TrainStatusEnum
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, NotFoundException
from app.utils.common import PaginationHandler
from app.utils.image_tools import convert_tif2jpg, DataTypeEnum, batch_async_cp_file, batch_async_cp_file_only, \
    batch_wait_cp_file
from app.blob.service import gen_download_file_url

LOG = logging.getLogger(__name__)

THUMBNAIL_PREFIX = "thumbnail_"


def check_dataspace_enhancement_task_status(space_id, data_workspace_id):
    # 取workspace下 最新的一条数据
    with sqlalchemy_session() as session:
        enhancement_task = (
            session.query(EnhancementTaskModel)
            .filter(
                EnhancementTaskModel.space_id == space_id, EnhancementTaskModel.data_workspace_id == data_workspace_id,
            )
            .first()
        )
        if enhancement_task:
            raise BadRequestException(
                gettext("Enhancement task already exists, if you want to create it, please delete the old task first")
            )
        else:
            return

def save_enhancement_picture(enhancement: EnhancementTaskModel, enhancement_files: list, session):
    """
    保存增强图片信息
    """
    n = 10000 if len(enhancement_files) > 10000 else 1000
    for chunk in range(0, len(enhancement_files), n):
        tmps = []
        for i in range(chunk, min(chunk + n, len(enhancement_files))):
            filename = enhancement_files[i]["filename"]
            filepath = enhancement_files[i]["filepath"]
            enhancement_name = filename if filename.startswith("enhancement_") else "enhancement_" + filename
            enhancement_temp_path = os.path.join(enhancement.enhancement_temp_path, enhancement_name)
            tmps.append(
                dict(
                    name=filename,
                    path=filepath,
                    index=i + 1,
                    enhancement_task_id=enhancement.id,
                    enhancement_temp_path=enhancement_temp_path,
                )
            )

        session.bulk_insert_mappings(EnhancementPictureModel, tmps)


def create_enhancement_task(enhancement: EnhancementTaskModel, enhancement_task_schema, dataspace: DataWorkSpaceModel):
    """
    创建增强任务
    """
    with sqlalchemy_session() as session:
        # 检查正在运行/创建的任务
        if not file_storage.exists(enhancement.enhancement_temp_path):
            file_storage.makedirs(enhancement.enhancement_temp_path)
        files = list_data_workspace_file(dataspace, DataTypeEnum.value_label[DataTypeEnum.IMG_FILE])

        # 检测索引范围
        begin_index = enhancement_task_schema["begin_index"]
        end_index = enhancement_task_schema["end_index"]
        begin = 0 if begin_index <= 0 else begin_index - 1
        end = len(files) if end_index > len(files) else end_index
        if begin > end:
            BadRequestException(gettext("Parameter error"))

        # 获取范围内的图片
        enhancement_files = [file["file_paths"] for file in files[begin:end]]
        enhancement.total = len(enhancement_files)
        session.add(enhancement)
        # 所有增强图片信息入库
        save_enhancement_picture(enhancement, enhancement_files, session)
        # 复制选中的文件到增强的临时文件

        migrate_dataspace2enhancement(
            enhancement.enhancement_temp_path, enhancement.data_workspace_id, enhancement_files
        )
        session.flush()

    return enhancement


def migrate_dataspace2enhancement(enhancement_temp_path, data_workspace_id, enhancement_files):

    for file in enhancement_files:
        # data_workspace_temp_path = os.path.join(config.TEMP_IMG_DIR, data_workspace_id)
        # 将增强的临时文件覆盖到工作去临时文件
        enhancement_path = file.get("enhancement_path")
        filepath = file.get("filepath")
        file_path = enhancement_path if enhancement_path else filepath
        file_name = file_path.split("/")[-1]
        dst_path = file_storage.join(enhancement_temp_path, file_name)
        if not file_path:
            continue
        batch_async_cp_file_only(file_storage.path_hijack(file_path), file_storage.path_hijack(dst_path))


def update_enhancement_task_status(enhancement: EnhancementTaskModel, status: str):
    """
    更新增强任务状态
    """
    with sqlalchemy_session() as session:
        enhancement_task = (
            session.query(EnhancementTaskModel)
            .filter(EnhancementTaskModel.id == enhancement.id, EnhancementTaskModel.space_id == enhancement.space_id,)
            .first()
        )

        if not enhancement_task:
            raise BadRequestException(gettext("The enhancement task was not found"))

        enhancement_task.status = status
        session.add(enhancement_task)
        session.flush()
        LOG.info("update {} task tatus {}".format(enhancement.id, status))


def update_enhancement_task_enhanced(enhancement: EnhancementTaskModel, count: int):
    """
    更新增强任务已标注图片数量
    """
    with sqlalchemy_session() as session:
        enhancement_task = (
            session.query(EnhancementTaskModel)
            .filter(EnhancementTaskModel.id == enhancement.id, EnhancementTaskModel.space_id == enhancement.space_id,)
            .first()
        )

        if not enhancement_task:
            raise BadRequestException(gettext("The enhancement task was not found"))

        enhancement_task.enhanced = count
        session.add(enhancement_task)
        session.flush()
        LOG.info("update {} task count {}".format(enhancement.id, count))


def get_enhancement_picture_list(enhancement: EnhancementTaskModel):
    """
    获取增强图片列表
    """
    with sqlalchemy_session() as session:
        enhancement_picture = (
            session.query(EnhancementPictureModel)
            .filter(EnhancementPictureModel.enhancement_task_id == enhancement.id)
            .all()
        )

        if not enhancement_picture:
            raise BadRequestException("The enhancement pictures was not found")

        return enhancement_picture


def update_enhancement_picture_status(picture_schema: dict, status=True):
    """
    更新增强图片状态状态
    """
    with sqlalchemy_session() as session:
        enhancement_picture = (
            session.query(EnhancementPictureModel)
            .filter(
                EnhancementPictureModel.name == picture_schema["name"],
                EnhancementPictureModel.enhancement_task_id == picture_schema["enhancement_task_id"],
            )
            .first()
        )

        if not enhancement_picture:
            LOG.info("{} picture not found".format(enhancement_picture.name))
        enhancement_picture.is_enhanced = status
        session.add(enhancement_picture)
        session.flush()
        LOG.info("{} enhanced".format(enhancement_picture.name))


def get_enhancement_task_by_dataspace(space_id, data_workspace_id):
    """
    获取增强任务信息
    """
    with sqlalchemy_session() as session:
        enhancement = (
            session.query(EnhancementTaskModel)
            .filter(
                EnhancementTaskModel.space_id == space_id, EnhancementTaskModel.data_workspace_id == data_workspace_id,
            )
            .order_by(EnhancementTaskModel.created_at.desc())
            .first()
        )
        if not enhancement:
            return {}, 200

        status, msg = get_schedule_task_status_v2(TaskTypeEnum.ImgEnhancement, enhancement.id)

        # Ready 在这里以为创建task任务失败
        if status == TaskStatusEnum.Ready:
            status = TaskStatusEnum.Failed
        setattr(enhancement, "status", status)
        # 以增强任务临时文件夹中生成的缩略图记数
        thumbnail_files = get_enhancement_thumbnail_file(enhancement.enhancement_temp_path)
        enhancement.enhanced = len(thumbnail_files)

        session.add(enhancement)
        session.flush()
        return enhancement


def get_enhancement_task(enhancement_task_id):
    """
    获取增强任务信息 回调更新
    """
    with sqlalchemy_session() as session:
        enhancement = session.query(EnhancementTaskModel).filter(EnhancementTaskModel.id == enhancement_task_id).first()
        if not enhancement:
            raise NotFoundException(gettext("enhancement task not found"))

        status, msg = get_schedule_task_status_v2(TaskTypeEnum.ImgEnhancement, enhancement.id)
        setattr(enhancement, "status", status)
        # 以增强任务临时文件夹中生成的缩略图记数
        thumbnail_files = get_enhancement_thumbnail_file(enhancement.enhancement_temp_path)
        enhancement.enhanced = len(thumbnail_files)

        session.add(enhancement)
        session.flush()
        return enhancement


def get_enhancement_thumbnail_file(path):
    """
    获取增强文件夹的缩略图
    """
    files = []
    file_type = DataTypeEnum.value_label[DataTypeEnum.IMG_FILE]
    file_path = file_storage.path_hijack(path)
    names = file_storage.search_file(file_path, THUMBNAIL_PREFIX)
    index = 1
    for name in names:
        file = os.path.split(name)[-1]
        if (file_type and name.split(".")[-1] in file_type) or file_type is None:
            files.append({"index": index, "file": file})
            index += 1
    return files


def delete_enhancement_task(space_id, enhancement_task_id):
    with sqlalchemy_session() as session:
        enhancement_task = get_enhancement_task_detail(space_id, enhancement_task_id)
        enhancement_task.delete()
        session.add(enhancement_task)
        # 删除所有的图片
        pictrues = (
            session.query(EnhancementPictureModel)
            .filter(EnhancementPictureModel.enhancement_task_id == enhancement_task_id)
            .all()
        )
        for picture in pictrues:
            picture.delete()
            session.add(picture)
        session.flush()
        # 删除该任务的临时图片文件夹
        deleteTempImgDir(enhancement_task.enhancement_temp_path)
    return {}, 200


def deleteTempImgDir(enhancement_temp_path):
    if file_storage.exists(enhancement_temp_path):
        file_storage.delete(enhancement_temp_path, ignore_errors=True)


def get_picture_url(space_id, enhancement_task_id, picture_index):
    with sqlalchemy_session() as session:
        enhancement_task = (
            session.query(EnhancementPictureModel)
            .join(EnhancementTaskModel, EnhancementTaskModel.id == EnhancementPictureModel.enhancement_task_id)
            .filter(
                EnhancementPictureModel.enhancement_task_id == enhancement_task_id,
                EnhancementPictureModel.index == picture_index,
                EnhancementTaskModel.space_id == space_id,
            )
            .first()
        )
        # 如果是tif格式，生成临时的jpg文件用于前台展示
        if enhancement_task.path.endswith(".tif"):
            tmp_dir = os.path.join(config.TEMP_IMG_DIR, enhancement_task_id)
            if not os.path.exists(tmp_dir):
                os.makedirs(tmp_dir)
            temp_jpg = os.path.join(
                config.TEMP_IMG_DIR,
                enhancement_task_id,
                enhancement_task.name[0 : len(enhancement_task.name) - 3] + "jpg",
            )
            if not os.path.exists(temp_jpg):
                convert_tif2jpg(enhancement_task.path, temp_jpg)
            enhancement_task.path = temp_jpg
        return enhancement_task


def check_enhancement_task_status(space_id, enhancement_task_id):
    with sqlalchemy_session() as session:
        enhancement_task = (
            session.query(EnhancementTaskModel)
            .filter(EnhancementTaskModel.space_id == space_id, EnhancementTaskModel.id == enhancement_task_id,)
            .first()
        )
        if not enhancement_task:
            raise NotFoundException(gettext("not found enhancement task {}".format(enhancement_task_id)))
        if enhancement_task.status != TrainStatusEnum.Creating:
            raise BadRequestException(gettext("enhancement task is runing"))

        return enhancement_task


def copy_code2enhancement_task(enhancement_task: EnhancementTaskModel):
    tmp_code_dir = file_storage.join(enhancement_task.enhancement_temp_path, "code")
    file_storage.copy_dir(config.IMG_ENHANCEMENT_CODE_DIR, tmp_code_dir)
    return tmp_code_dir


def convert_enhancement2job_data(enhancement_task: EnhancementTaskModel):
    """
    将图像批量任务数据转换为调度服务创建资源需要的数据格式
    """
    job_json = {"containers": []}

    # 任务容器资源要求
    container_config_data = enhancement_task.container_resource_json

    # 复制code 到增强任务临时文件夹中
    tmp_code_dir = copy_code2enhancement_task(enhancement_task)
    # 配置挂载卷
    job_json["volumes"] = [
        # # 增强代码目录, 需要真实目录
        {"host_path": file_storage.path_hijack(tmp_code_dir), "name": "code"},
        # 增强的临时文件目录 绝对路径
        {"host_path": file_storage.path_hijack(enhancement_task.enhancement_temp_path), "name": "enhancement-file"},
    ]
    # 配置容器配置(单容器)
    container_config = {}
    # 挂载载容器中的路径
    mount_path = f"/temp/{enhancement_task.id}"
    # 容器的启动命令参数列表

    # 运行命令
    # container_config["commands"] = ["/usr/local/bin/python /app/main.py "]
    container_config["envs"] = [
        {"name": "MOUNT_PATH", "value": mount_path},
        {"name": "ENHANCED_PARAMETERS", "value": json.dumps(enhancement_task.enhanced_parameters)},
    ]
    # # 转移到参数 路径 + 调整参数
    # container_config["args"] = [mount_path, enhancement_task.enhanced_parameters]
    # 环境变量
    # 镜像 暂定
    container_config["image"] = config.REGISTRY + "img-enhan-base:1.3"
    container_config["imagePullPolicy"] = "Always"

    # 挂载卷
    container_config["mounts"] = [
        # 挂载训练代码
        {"mount_path": "/app", "name": "code"},
        # 挂载临时图片目录
        {"mount_path": mount_path, "name": "enhancement-file"},
    ]
    # 资源配置 cpu、gpu、memory, //limit一般情况下比request的值要大一些
    container_config["resource"] = {
        "limit": {
            "cpu": int(container_config_data.get("cpu", 0) * 1000),
            "gpu": container_config_data.get("gpu", 0),
            "memory": int(container_config_data.get("memory", 0) * 1024),
        },
        "request": {
            "cpu": int(container_config_data.get("cpu", 0) * 1000),
            "gpu": container_config_data.get("gpu", 0),
            "memory": int(container_config_data.get("memory", 0) * 1024),
        },
    }

    # 配置工作目录
    container_config["work_dir"] = "/app"
    job_json["containers"].append(container_config)

    # 配置job_id
    job_json["job_id"] = f"img_enhancement_{enhancement_task.id}"
    # 配置meta_info
    job_json["meta_info"] = {"namespace": f"{enhancement_task.space.name}", "task_id": enhancement_task.id}
    job_json["enable_service"] = False
    job_json["service_info"] = None

    return job_json


def create_enhancement_job(enhancement_task: EnhancementTaskModel):
    """
    创建增强任务Job
    """

    # 将增强中的数据转换成调度服务所需要的json
    job_data = convert_enhancement2job_data(enhancement_task)
    enhancement_task.job_config = job_data
    # 增强任务创建后，调动底层创建资源执行任务
    create_schedule_task(TaskTypeEnum.ImgEnhancement, job_data, enhancement_task.name)

    return enhancement_task


def get_enhancement_task_detail(space_id, enhancement_task_id):
    with sqlalchemy_session() as session:
        enhancement_task = (
            session.query(EnhancementTaskModel)
            .filter(EnhancementTaskModel.id == enhancement_task_id, EnhancementTaskModel.space_id == space_id)
            .first()
        )
        if not enhancement_task:
            raise NotFoundException(gettext("not found enhancement task {}".format(enhancement_task_id)))
        return enhancement_task


def pagelist_enhancement_file(enhancement_task, file_name=THUMBNAIL_PREFIX, file_type=None, is_paginate=True):
    """从增强结果文件(分页)

    Args:
        enhancement_task (增强任务对象): [description]
        file_type ([type], optional): 文件类型. 例如：[tif, jpg].
        file_name (文件名)
        THUMBNAIL_PREFIX: 因有增强后的文件重新增强，这里以生成缩略图为准认为图片已增强

    Returns:
        [type]: [description]
    """

    if file_name:
        files = []
        names = file_storage.search_file(enhancement_task.enhancement_temp_path, file_name)
        index = 1
        for name in names:
            file = os.path.split(name)[-1]
            if (file_type and name.split(".")[-1] in file_type) or file_type is None:
                files.append({"index": index, "file": file})
                index += 1
    else:
        index = 1
        files = []
        for i in file_storage.list_dir_file(enhancement_task.enhancement_temp_path):
            if (file_type and i.split(".")[-1] in file_type) or file_type is None:
                files.append({"index": index, "file": i})
                index += 1

    if is_paginate:
        p = PaginationHandler(files)
        p.data = [
            {
                "index": i["index"],
                "file_paths": gen_enhancement_file_detail(enhancement_task.enhancement_temp_path, i["file"]),
            }
            for i in p.data
        ]
    else:
        p = [
            {
                "index": i["index"],
                "file_paths": gen_enhancement_file_detail(enhancement_task.enhancement_temp_path, i["file"]),
            }
            for i in files
        ]
    return p


def migrate_enhancement2dataspace(space_id, enhancement_task_id, data_workspace_id):

    enhancement_task = get_enhancement_task_detail(space_id, enhancement_task_id)

    if enhancement_task.data_workspace_id != data_workspace_id:
        raise BadRequestException("dataspace id error")
    data_workspace_temp_path = file_storage.join(config.TEMP_IMG_DIR, data_workspace_id)
    # 将增强的临时文件覆盖到工作去临时文件
    batch_wait_cp_file(
        file_storage.path_hijack(enhancement_task.enhancement_temp_path),
        file_storage.path_hijack(data_workspace_temp_path),
    )

    return

def cancel_enhancement_task_job(space_id, enhancement_task_id):
    """增强任务job取消排队"""
    enhancement_task = get_enhancement_task_detail(space_id, enhancement_task_id)
    if not enhancement_task:
        raise NotFoundException(gettext("not found enhancement task"))
    status = cancel_schedule_task_status(enhancement_task.id)
    with sqlalchemy_session() as session:
        setattr(enhancement_task, "status", status)
        session.add(enhancement_task)
        session.flush()
    return enhancement_task


def stop_enhancement_task_job(space_id, enhancement_task_id):
    """终止图片增强job"""
    enhancement_task = get_enhancement_task_detail(space_id, enhancement_task_id)
    if not enhancement_task:
        raise NotFoundException(gettext("not found enhancement task"))
    status = stop_schedule_task_status(enhancement_task.id)
    with sqlalchemy_session() as session:
        setattr(enhancement_task, "status", status)
        session.add(enhancement_task)
        session.flush()
    return enhancement_task


def restart_enhancement_task_job(space_id, enhancement_task_id):
    """重启图片增强job"""
    enhancement_task = get_enhancement_task_detail(space_id, enhancement_task_id)
    if not enhancement_task:
        raise NotFoundException(gettext("not found enhancement task"))
    status = restart_schedule_task_status(enhancement_task.id)
    with sqlalchemy_session() as session:
        setattr(enhancement_task, "status", status)
        session.add(enhancement_task)
        session.flush()
    return enhancement_task


def delete_enhancement_task_job(space_id, enhancement_task_id):
    """关闭图片增强job"""
    delete_schedule_task_status(enhancement_task_id)
    return {}, 200


@register_callback(TaskTypeEnum.ImgEnhancement, TrainStatusEnum.Creating)
def create_task_callback(task_id, task_status):
    """
    开始训练状态回调
    """
    with sqlalchemy_session() as session:
        train = get_enhancement_task(task_id)
        # 更新开始时间
        train.updated_at = time.time()
        session.add(train)


@register_callback(TaskTypeEnum.ImgEnhancement, TrainStatusEnum.Success)
def success_task_callback(task_id, task_status):
    """
    训练任务成功回调函数
    """
    with sqlalchemy_session() as session:
        train = get_enhancement_task(task_id)
        # 更新开始时间
        train.updated_at = time.time()
        session.add(train)
        session.flush()


@register_callback(TaskTypeEnum.ImgEnhancement, TrainStatusEnum.Running)
def Run_task_callback(task_id, task_status):
    """
    开始训练状态回调
    """
    with sqlalchemy_session() as session:
        train = get_enhancement_task(task_id)
        # 更新开始时间
        train.updated_at = time.time()
        session.add(train)
        session.flush()


@register_callback(TaskTypeEnum.ImgEnhancement, TrainStatusEnum.Failed)
def failed_task_callback(task_id, task_status):
    """
    开始训练状态回调
    """
    with sqlalchemy_session() as session:
        train = get_enhancement_task(task_id)
        # 更新开始时间
        train.updated_at = time.time()
        session.add(train)
        session.flush()


def gen_enhancement_file_detail(enhancement_temp_path, file_name):
    """获取增强后图片详情
    enhancement_temp_path: 增强任务临时路径
    file_name: 文件名
    """
    data = dict()
    data["filename"] = file_name.replace("enhancement_", "").replace("thumbnail_", "")
    # 图像增强文件存储路径
    data["enhancement_path"] = file_storage.join(enhancement_temp_path, file_name)
    # 原始文件外链
    data["thumbnail_path"] = file_storage.join(enhancement_temp_path, file_name.replace("enhancement", "thumbnail"))
    # 缩略图外链
    data["thumbnail_url"] = gen_download_file_url(data["thumbnail_path"])
    # 图像增强文件外链
    data["enhancement_url"] = gen_download_file_url(data["enhancement_path"])

    return data
