import logging
import time
from uuid import uuid4

from flask import request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import get_current_user
from app.config.common import config
from app.dataspace.service import get_dataspace
from app.scheduler.models import TaskStatusEnum
from app.scheduler.utils import check_resources_and_task_count
from app.utils import file_storage
from app.utils.api_exception import BadRequestException
from app.utils.common import generate_random_str
from app.utils.image_tools import DataTypeEnum
from app.videoframe.models import VideoframeTaskModel
from app.videoframe.schema import VideoframeTaskSchema
from app.videoframe.service import get_videoframe_task_by_dataspace, \
    check_dataspace_videoframe_task_status, create_videoframe_task, create_videoframe_job, get_videoframe_task_detail, \
    pagelist_videoframe_file, cancel_videoframe_task_job, stop_videoframe_task_job, delete_videoframe_task_job, \
    migrate_videoframe2dataspace, delete_videoframe_task, update_dataspace_file_count

LOG = logging.getLogger(__name__)


def get_videoframe_task_view(space_id):
    current_user = get_current_user()
    user_id = current_user.id
    data_workspace_id = request.args.get("data_workspace_id")
    videoframe = get_videoframe_task_by_dataspace(space_id, data_workspace_id)
    return videoframe


def create_videoframe_task_view(space_id):
    current_user = get_current_user()
    user_id = current_user.id
    videoframe_task_schema, _ = VideoframeTaskSchema(
        only=("data_workspace_id", "video_name", "videoframe_type", "videoframe_parameters", "container_resource_json", "total")
    ).load(request.get_json())

    data_workspace_id = videoframe_task_schema["data_workspace_id"]
    # 检查参数
    container_resource_json = videoframe_task_schema.get("container_resource_json", {})
    cpu = container_resource_json.get("cpu", 0)
    gpu = container_resource_json.get("gpu", 0)
    memory = container_resource_json.get("memory", 0)
    if cpu == gpu == memory == 0:
        raise BadRequestException(gettext("Parameter erro"))

    # 检查剩余资源
    check_resources_and_task_count(space_id, cpu, gpu, memory)

    # 检查工作区任务
    check_dataspace_videoframe_task_status(space_id, data_workspace_id)

    # 获取工作台信息
    dataspace = get_dataspace(space_id, data_workspace_id)
    rondomStr = generate_random_str(5)
    name = f"{dataspace.name}-videoframe-{rondomStr}-{int(time.time())}"
    task_id = str(uuid4())
    videoframe_task = VideoframeTaskModel(
        id=task_id,
        name=name,
        data_workspace_id=data_workspace_id,
        video_name=videoframe_task_schema["video_name"],
        videoframe_type=videoframe_task_schema["videoframe_type"],
        videoframe_parameters=videoframe_task_schema["videoframe_parameters"],
        container_resource_json=videoframe_task_schema["container_resource_json"],
        status=TaskStatusEnum.Creating,
        total=videoframe_task_schema["total"],
        user_id=user_id,
        space_id=space_id,
        videoframe_temp_path=file_storage.path_release(file_storage.join(config.TEMP_IMG_DIR, task_id)),
    )

    try:
        # 创建增强任务
        create_videoframe_task(videoframe_task, dataspace)
        # 创建job
        videoframe_task = create_videoframe_job(videoframe_task)
    except Exception as e:
        LOG.error(f"create videoframe task {videoframe_task.id} job failed : {e}")
        videoframe_task.status = TaskStatusEnum.Failed
    return videoframe_task


def get_videoframe_file_list_view(space_id, videoframe_task_id):
    """
    获取抽帧后图片list-分页
    """
    current_user = get_current_user()
    user_id = current_user.id
    videoframe_task = get_videoframe_task_detail(space_id, videoframe_task_id)
    # 获取抽帧后产生的图片
    videoframe_files = pagelist_videoframe_file(
        videoframe_task=videoframe_task, file_type=DataTypeEnum.value_label[DataTypeEnum.IMG_FILE]
    )
    return videoframe_files


def videoframe_task_job_action_view(space_id, videoframe_task_id):
    """图片视频抽帧job操作"""
    req = request.get_json()
    status = req["status"]
    # 取消排队
    if status == TaskStatusEnum.Cancel:
        videoframe_task = cancel_videoframe_task_job(space_id, videoframe_task_id)
    # 终止任务
    elif status == TaskStatusEnum.Stopped:
        videoframe_task = stop_videoframe_task_job(space_id, videoframe_task_id)
    # 关闭工作台
    elif status == TaskStatusEnum.Deleted:
        videoframe_task = delete_videoframe_task_job(space_id, videoframe_task_id)
    else:
        raise BadRequestException(gettext("wrong status"))

    return videoframe_task


def migrate_videoframe2dataspace_view(space_id, videoframe_task_id):
    """
    迁移增强后的数据到工作台
    """
    videoframe_task_schema, _ = VideoframeTaskSchema(only=("data_workspace_id",)).load(request.get_json())
    data_workspace_id = videoframe_task_schema.get("data_workspace_id")
    # 迁移数据
    migrate_videoframe2dataspace(space_id, videoframe_task_id, data_workspace_id)
    # 更新工作文件数量信息
    update_dataspace_file_count(space_id, data_workspace_id)
    # 删除job
    try:
        delete_videoframe_task_job(space_id, videoframe_task_id)
    except Exception as e:
        LOG.warning(f"delete {videoframe_task_id} {str(e)}")
    # 删除任务
    delete_videoframe_task(space_id, videoframe_task_id)
    return {}, 200


def delete_videoframe_task_view(space_id, videoframe_task_id):
    """
    删除增强任务/关闭工作台
    """
    # 删除job
    try:
        delete_videoframe_task_job(space_id, videoframe_task_id)
    except Exception as e:
        LOG.warning(f"delete {videoframe_task_id} {str(e)}")
    # 删除任务
    delete_videoframe_task(space_id, videoframe_task_id)
    return {}, 200
