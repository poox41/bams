import logging
import logging
import time
from uuid import uuid4

from flask import request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import get_current_user
from app.config.common import config
from app.dataspace.service import get_dataspace
from app.enhancement.models import EnhancementTaskModel
from app.enhancement.schema import EnhancementTaskSchema
from app.enhancement.service import (
    create_enhancement_task,
    create_enhancement_job,
    check_dataspace_enhancement_task_status,
    get_enhancement_task_detail,
    pagelist_enhancement_file,
    delete_enhancement_task,
    migrate_enhancement2dataspace,
    cancel_enhancement_task_job,
    stop_enhancement_task_job,
    delete_enhancement_task_job,
    get_enhancement_task_by_dataspace,
)
from app.scheduler.models import TaskStatusEnum
from app.scheduler.utils import check_resources_and_task_count
from app.utils import file_storage
from app.utils.api_exception import BadRequestException
from app.utils.common import generate_random_str
from app.utils.image_tools import DataTypeEnum

LOG = logging.getLogger(__name__)


def get_enhancement_task_view(space_id):
    current_user = get_current_user()
    user_id = current_user.id
    data_workspace_id = request.args.get("data_workspace_id")
    enhancement = get_enhancement_task_by_dataspace(space_id, data_workspace_id)
    return enhancement


def create_enhancement_task_view(space_id):
    current_user = get_current_user()
    user_id = current_user.id
    enhancement_task_schema, _ = EnhancementTaskSchema(
        only=("data_workspace_id", "begin_index", "end_index", "enhanced_parameters", "container_resource_json")
    ).load(request.get_json())

    data_workspace_id = enhancement_task_schema["data_workspace_id"]
    # 检查参数
    container_resource_json = enhancement_task_schema.get("container_resource_json", {})
    cpu = container_resource_json.get("cpu", 0)
    gpu = container_resource_json.get("gpu", 0)
    memory = container_resource_json.get("memory", 0)
    if cpu == gpu == memory == 0:
        raise BadRequestException(gettext("Parameter erro"))

    # 检查剩余资源
    check_resources_and_task_count(space_id, cpu, gpu, memory)

    # 检查工作区任务
    check_dataspace_enhancement_task_status(space_id, data_workspace_id)

    # 获取工作台信息
    dataspace = get_dataspace(space_id, data_workspace_id)
    rondomStr = generate_random_str(5)
    name = f"{dataspace.name}-enhance-{rondomStr}-{int(time.time())}"
    task_id = str(uuid4())
    enhancement_task = EnhancementTaskModel(
        id=task_id,
        name=name,
        data_workspace_id=data_workspace_id,
        enhanced_parameters=enhancement_task_schema["enhanced_parameters"],
        container_resource_json=enhancement_task_schema["container_resource_json"],
        status=TaskStatusEnum.Creating,
        user_id=user_id,
        space_id=space_id,
        enhancement_temp_path=file_storage.path_release(file_storage.join(config.TEMP_IMG_DIR, task_id)),
    )

    try:
        # 创建增强任务
        create_enhancement_task(enhancement_task, enhancement_task_schema, dataspace)
        # # 检查任务状态 创建job
        # check_enhancement_task_status(space_id, enhancement_task.id)
        # 创建job
        enhancement_task = create_enhancement_job(enhancement_task)
    except Exception as e:
        LOG.error(f"create enhancement task {enhancement_task.id} job failed : {e}")
        enhancement_task.status = TaskStatusEnum.Failed
    return enhancement_task


def get_enhancement_file_list_view(space_id, enhancement_task_id):
    """
    获取增强后图片list-分页
    """
    current_user = get_current_user()
    user_id = current_user.id
    enhancement_task = get_enhancement_task_detail(space_id, enhancement_task_id)
    # 获取增强后的临时图片
    enhancement_files = pagelist_enhancement_file(
        enhancement_task=enhancement_task, file_type=DataTypeEnum.value_label[DataTypeEnum.IMG_FILE]
    )

    return enhancement_files


def delete_enhancement_task_view(space_id, enhancement_task_id):
    """
    删除增强任务/关闭工作台
    """
    # 删除job
    try:
        delete_enhancement_task_job(space_id, enhancement_task_id)
    except Exception as e:
        LOG.warning(f"delete {enhancement_task_id} {str(e)}")
    # 删除任务
    delete_enhancement_task(space_id, enhancement_task_id)
    return {}, 200


def migrate_enhancement2dataspace_view(space_id, enhancement_task_id):
    """
    迁移增强后的数据到工作台
    """
    enhancement_task_schema, _ = EnhancementTaskSchema(only=("data_workspace_id",)).load(request.get_json())
    data_workspace_id = enhancement_task_schema.get("data_workspace_id")
    # 迁移数据
    migrate_enhancement2dataspace(space_id, enhancement_task_id, data_workspace_id)
    # 删除job
    try:
        delete_enhancement_task_job(space_id, enhancement_task_id)
    except Exception as e:
        LOG.warning(f"delete {enhancement_task_id} {str(e)}")
    # 删除任务
    delete_enhancement_task(space_id, enhancement_task_id)
    return {}, 200


def enhancement_task_job_action_view(space_id, enhancement_task_id):
    """图片批量增强job操作"""
    req = request.get_json()
    status = req["status"]
    # 取消排队
    if status == TaskStatusEnum.Cancel:
        enhancement_task = cancel_enhancement_task_job(space_id, enhancement_task_id)
    # 终止任务
    elif status == TaskStatusEnum.Stopped:
        enhancement_task = stop_enhancement_task_job(space_id, enhancement_task_id)
    # 关闭工作台
    elif status == TaskStatusEnum.Deleted:
        enhancement_task = delete_enhancement_task_job(space_id, enhancement_task_id)
    else:
        raise BadRequestException(gettext("wrong status"))

    return enhancement_task
