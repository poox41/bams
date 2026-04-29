import json
import os

from flask_babel import lazy_gettext as gettext

from app.blob.service import gen_download_file_url
from app.config.common import config
from app.dataspace.models import DataWorkSpaceModel
from app.dataspace.service import gen_workspace_file_detail, _gen_worksapce_detail_thumbnail_path
from app.scheduler.models import TaskTypeEnum, TaskStatusEnum
from app.scheduler.utils import (
    get_schedule_task_status_v2,
    create_schedule_task,
    cancel_schedule_task_status,
    stop_schedule_task_status,
    restart_schedule_task_status,
    delete_schedule_task_status,
)
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, NotFoundException
from app.utils.common import PaginationHandler
from app.utils.image_tools import DataTypeEnum, batch_async_cp_file_only, batch_wait_cp_file
from app.videoframe.models import VideoframeTaskModel


def get_videoframe_task_by_dataspace(space_id, data_workspace_id):
    """
    获取视频抽帧任务信息
    """
    with sqlalchemy_session() as session:
        videoframe = (
            session.query(VideoframeTaskModel)
            .filter(
                VideoframeTaskModel.space_id == space_id, VideoframeTaskModel.data_workspace_id == data_workspace_id,
            )
            .order_by(VideoframeTaskModel.created_at.desc())
            .first()
        )
        if not videoframe:
            return {}, 200

        status, msg = get_schedule_task_status_v2(TaskTypeEnum.VideoFrame, videoframe.id)

        # Ready 在这里以为创建task任务失败
        if status == TaskStatusEnum.Ready:
            status = TaskStatusEnum.Failed
        setattr(videoframe, "status", status)
        # 以临时文件夹中生成的图片计数
        frame_pictures = get_videoframe_picture(videoframe.videoframe_temp_path)
        videoframe.framed = len(frame_pictures)

        session.add(videoframe)
        session.flush()
        return videoframe


def get_videoframe_picture(path):
    """
    获取抽帧文件夹新增的图片
    """
    files = []
    file_type = DataTypeEnum.value_label[DataTypeEnum.IMG_FILE]
    file_path = file_storage.path_hijack(path)
    names = file_storage.list_dir_file(file_path)
    index = 1
    for name in names:
        file = os.path.split(name)[-1]
        if (file_type and name.split(".")[-1] in file_type) or file_type is None:
            if file_storage.basename(name).startswith("thumbnail_"):
                continue
            files.append({"index": index, "file": file})
            index += 1
    return files


def check_dataspace_videoframe_task_status(space_id, data_workspace_id):
    """
    查看抽帧任务状态
    """

    # 取workspace下 最新的一条数据
    with sqlalchemy_session() as session:
        videoframe_task = (
            session.query(VideoframeTaskModel)
            .filter(
                VideoframeTaskModel.space_id == space_id, VideoframeTaskModel.data_workspace_id == data_workspace_id,
            )
            .first()
        )
        if videoframe_task:
            raise BadRequestException(
                gettext("videoframe task already exists, if you want to create it, please delete the old task first")
            )
        else:
            return


def create_videoframe_task(videoframe: VideoframeTaskModel, dataspace: DataWorkSpaceModel):
    """
    创建视频抽帧任务
    """
    with sqlalchemy_session() as session:
        # 检查正在运行/创建的任务
        if not file_storage.exists(videoframe.videoframe_temp_path):
            file_storage.makedirs(videoframe.videoframe_temp_path)
        files = gen_workspace_file_detail(dataspace.id, videoframe.video_name)
        # 将抽帧的视频备份到临时文件夹
        migrate_dataspace2videoframe(videoframe, files)
        session.add(videoframe)
        session.flush()

    return videoframe


def migrate_dataspace2videoframe(videoframe: VideoframeTaskModel, files):
    """
    复制文件到抽帧临时目录
    """
    # 获取文件路径
    filepath = files["filepath"]
    dst_path = file_storage.join(videoframe.videoframe_temp_path, videoframe.video_name)
    batch_async_cp_file_only(file_storage.path_hijack(filepath), file_storage.path_hijack(dst_path))


def create_videoframe_job(videoframe_task: VideoframeTaskModel):
    """
    创建视频抽帧任务Job
    """

    # 将增强中的数据转换成调度服务所需要的json
    job_data = convert_videoframe_task2job_data(videoframe_task)
    videoframe_task.job_config = job_data
    # 增强任务创建后，调动底层创建资源执行任务
    create_schedule_task(TaskTypeEnum.VideoFrame, job_data, videoframe_task.name)

    return videoframe_task


def convert_videoframe_task2job_data(videoframe_task: VideoframeTaskModel):
    """
    将视频抽帧任务数据转换为调度服务创建资源需要的数据格式
    """
    job_json = {"containers": []}

    # 任务容器资源要求
    container_config_data = videoframe_task.container_resource_json

    # 复制code 到增强任务临时文件夹中
    tmp_code_dir = copy_code2videoframe_task(videoframe_task)
    # 配置挂载卷
    job_json["volumes"] = [
        # # 增强代码目录, 需要真实目录
        {"host_path": file_storage.path_hijack(tmp_code_dir), "name": "code"},
        # 增强的临时文件目录 绝对路径
        {"host_path": file_storage.path_hijack(videoframe_task.videoframe_temp_path), "name": "videoframe-file"},
    ]
    # 配置容器配置(单容器)
    container_config = {}
    # 挂载载容器中的路径
    mount_path = f"/temp/{videoframe_task.id}"
    # 容器的启动命令参数列表

    # 运行命令
    # container_config["commands"] = ["/usr/local/bin/python /app/main.py "]
    # 环境变量
    container_config["envs"] = [
        {"name": "MOUNT_PATH", "value": mount_path},
    ]
    # # 转移到参数 路径 + 调整参数
    container_config["args"] = [
        "-p",
        f"{videoframe_task.videoframe_type}",
        "-t",
        f"{videoframe_task.videoframe_parameters}",
    ]
    # 镜像
    container_config["image"] = config.REGISTRY + "videoframe-base:1.0"
    container_config["imagePullPolicy"] = "Always"

    # 挂载卷
    container_config["mounts"] = [
        # 挂载训练代码
        {"mount_path": "/app", "name": "code"},
        # 挂载临时图片目录
        {"mount_path": mount_path, "name": "videoframe-file"},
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
    job_json["job_id"] = f"videoframe_{videoframe_task.id}"
    # 配置meta_info
    job_json["meta_info"] = {"namespace": f"{videoframe_task.space.name}", "task_id": videoframe_task.id}
    job_json["enable_service"] = False
    job_json["service_info"] = None

    return job_json


def copy_code2videoframe_task(videoframe_task: VideoframeTaskModel):
    """
    复制预制代码到任务文件夹
    """
    tmp_code_dir = file_storage.join(videoframe_task.videoframe_temp_path, "code")
    file_storage.copy_dir(config.IMG_VIDEOFRAME_CODE_DIR, tmp_code_dir)
    return tmp_code_dir


def get_videoframe_task_detail(space_id, videoframe_task_id):
    """
    获取抽怎任务详情
    """
    with sqlalchemy_session() as session:
        videoframe_task = (
            session.query(VideoframeTaskModel)
            .filter(VideoframeTaskModel.id == videoframe_task_id, VideoframeTaskModel.space_id == space_id)
            .first()
        )
        if not videoframe_task:
            raise NotFoundException(gettext(f"not found videoframe task"))
    return videoframe_task


def pagelist_videoframe_file(videoframe_task, file_name=None, file_type=None, is_paginate=True):
    """从视频抽帧结果文件(分页)

    Args:
        videoframe_task (抽帧任务对象): [description]
        file_type ([type], optional): 文件类型. 例如：[mp4].
        file_name (文件名)
    Returns:
        [type]: [description]
    """

    if file_name:
        files = []
        names = file_storage.search_file(videoframe_task.videoframe_temp_path, file_name)
        index = 1
        for name in names:
            file = os.path.split(name)[-1]
            if (file_type and name.split(".")[-1] in file_type) or file_type is None:
                if file_storage.basename(name).startswith("thumbnail_"):
                    continue
                files.append({"index": index, "file": file})
                index += 1
    else:
        index = 1
        files = []
        for i in file_storage.list_dir_file(videoframe_task.videoframe_temp_path):
            if (file_type and i.split(".")[-1] in file_type) or file_type is None:
                if file_storage.basename(i).startswith("thumbnail_"):
                    continue
                files.append({"index": index, "file": i})
                index += 1

    if is_paginate:
        p = PaginationHandler(files)
        p.data = [
            {"index": i["index"], "file_paths": gen_videoframe_file_detail(videoframe_task, i["file"]),} for i in p.data
        ]
    else:
        p = [
            {"index": i["index"], "file_paths": gen_videoframe_file_detail(videoframe_task, i["file"]),} for i in files
        ]
    return p


def gen_videoframe_file_detail(videoframe_task, file_name):
    """获取抽帧后图片详情
    videoframe_temp_path: 视频抽帧任务临时路径
    file_name: 文件名
    """
    data = dict()
    data["filename"] = file_name
    # 图像增强文件存储路径
    data["filepath"] = file_storage.join(videoframe_task.videoframe_temp_path, file_name)
    # 原始文件外链
    data["file_url"] = gen_download_file_url(data["filepath"])
    data["thumbnail_path"] = _gen_worksapce_detail_thumbnail_path(videoframe_task.id, data["filename"])
    # 原始文件外链
    data["thumbnail_url"] = gen_download_file_url(data["thumbnail_path"])

    return data


def cancel_videoframe_task_job(space_id, videoframe_task_id):
    """抽帧任务job取消排队"""
    videoframe_task = get_videoframe_task_detail(space_id, videoframe_task_id)
    if not videoframe_task:
        raise NotFoundException(gettext("not found videoframe task"))
    status = cancel_schedule_task_status(videoframe_task.id)
    with sqlalchemy_session() as session:
        setattr(videoframe_task, "status", status)
        session.add(videoframe_task)
        session.flush()
    return videoframe_task


def stop_videoframe_task_job(space_id, videoframe_task_id):
    """终止抽帧job"""
    videoframe_task = get_videoframe_task_detail(space_id, videoframe_task_id)
    if not videoframe_task:
        raise NotFoundException(gettext("not found videoframe task"))
    status = stop_schedule_task_status(videoframe_task.id)
    with sqlalchemy_session() as session:
        setattr(videoframe_task, "status", status)
        session.add(videoframe_task)
        session.flush()
    return videoframe_task


def restart_videoframe_task_job(space_id, videoframe_task_id):
    """重启抽帧job"""
    videoframe_task = get_videoframe_task_detail(space_id, videoframe_task_id)
    if not videoframe_task:
        raise NotFoundException(gettext("not found videoframe task"))
    status = restart_schedule_task_status(videoframe_task.id)
    with sqlalchemy_session() as session:
        setattr(videoframe_task, "status", status)
        session.add(videoframe_task)
        session.flush()
    return videoframe_task


def delete_videoframe_task_job(space_id, videoframe_task_id):
    """关闭抽帧job"""
    delete_schedule_task_status(videoframe_task_id)
    return {}, 200


def deleteTempVideoDir(videoframe_temp_path):
    """
    删除视频抽帧临时文件夹
    """
    if file_storage.exists(videoframe_temp_path):
        file_storage.delete(videoframe_temp_path, ignore_errors=True)


def delete_videoframe_task(space_id, videoframe_task_id):
    """
    删除视频抽帧任务
    """
    with sqlalchemy_session() as session:
        videoframe_task = get_videoframe_task_detail(space_id, videoframe_task_id)
        videoframe_task.delete()
        session.add(videoframe_task)
        session.flush()
        # 删除该任务的临时图片文件夹
        deleteTempVideoDir(videoframe_task.videoframe_temp_path)
    return {}, 200


def migrate_videoframe2dataspace(space_id, videoframe_task_id, data_workspace_id):
    """
    迁移临时文件夹下的文件到工作台
    """
    videoframe_task = get_videoframe_task_detail(space_id, videoframe_task_id)

    if videoframe_task.data_workspace_id != data_workspace_id:
        raise BadRequestException("dataspace id error")
    data_workspace_path = file_storage.join(config.DATAWORKSPACE_AREA, data_workspace_id)
    tmp_dataspace_path = file_storage.join(config.TEMP_IMG_DIR, data_workspace_id)
    # 将原始图片迁移到工作区
    batch_wait_cp_file(
        origin_path=file_storage.path_hijack(videoframe_task.videoframe_temp_path),
        dst_path=file_storage.path_hijack(data_workspace_path),
        file_type=DataTypeEnum.value_label[DataTypeEnum.IMG_FILE],
        match_start="opposite",
        word="thumbnail",
    )
    # 将缩略图迁移到工作区临时目录
    batch_wait_cp_file(
        origin_path=file_storage.path_hijack(videoframe_task.videoframe_temp_path),
        dst_path=file_storage.path_hijack(tmp_dataspace_path),
        file_type=DataTypeEnum.value_label[DataTypeEnum.IMG_FILE],
        match_start="just",
        word="thumbnail",
    )

    return


def update_dataspace_file_count(space_id, data_workspace_id):
    with sqlalchemy_session() as session:
        data_workspace = session.query(DataWorkSpaceModel).filter(
            DataWorkSpaceModel.id == data_workspace_id, DataWorkSpaceModel.space_id == space_id
        ).first()

        if not data_workspace:
            raise NotFoundException(gettext("not found data workspace"))

        data_workspace.file_count = len(file_storage.list_dir_file(data_workspace.dst_path))
        session.add(data_workspace)
        session.flush()
