from flask import request
from flask_babel import gettext

from app.model_repo.utils import get_model_repo_by_id_or_name, get_model_version_by_id_or_ver
from app.model_service.schema import ModelServiceBaseSchema
from app.model_service.service import (
    list_model_service,
    create_model_service,
    get_model_service_detail,
    get_model_service_template_code,
    get_model_service_url,
    delete_model_server_by_id,
    get_model_service_task_pod,
    get_model_service_task_container_log,
    create_model_service_workspace,
    add_model_service_resource, check_model_service,
)
from app.scheduler.models import TaskStatusEnum
from app.scheduler.utils import cancel_schedule_task_status, restart_schedule_task_status, stop_schedule_task_status, \
    check_resources_and_task_count
from app.utils.api_exception import BadRequestException


def list_model_service_view(space_id):
    """
    model_service列表视图函数
    """
    q = request.args.get("q")
    return list_model_service(space_id, q)


def create_model_service_view(space_id):
    """
    创建模型服务
    """
    model_service_schema, _ = ModelServiceBaseSchema(
        only=("name", "model_repo_id", "model_version_id", "predict_framework", "description",)
    ).load(request.get_json())
    # 检查名称是否存在
    check_model_service(model_service_schema["name"])
    model_repo_id = model_service_schema["model_repo_id"]
    version_id = model_service_schema["model_version_id"]
    model_ver = get_model_version_by_id_or_ver(model_repo_id, ver_id=version_id)
    return create_model_service(space_id, model_service_schema, model_ver)


def create_model_service_workspace_view(space_id, model_service_id):
    """
    创建模型服务工作台
    """
    model_service_schema, _ = ModelServiceBaseSchema(only=("container_resource_json",)).load(request.get_json())

    container_resource_json = model_service_schema["container_resource_json"]
    # 检查剩余资源
    cpu = container_resource_json.get("cpu", 0)
    gpu = container_resource_json.get("gpu", 0)
    memory = container_resource_json.get("memory", 0)
    if cpu == gpu == memory == 0:
        raise BadRequestException(gettext("Parameter erro"))
    check_resources_and_task_count(space_id, cpu, gpu, memory)
    model_service = add_model_service_resource(space_id, model_service_id, container_resource_json)
    model_ver = get_model_version_by_id_or_ver(model_service.model_repo_id, ver_id=model_service.model_version_id)
    return create_model_service_workspace(space_id, model_service, model_ver)


def get_model_service_detail_view(space_id, model_service_id):
    """
    获取模型服务详情
    """
    # 获取模型服务
    model_service = get_model_service_detail(space_id, model_service_id)
    model_version = get_model_version_by_id_or_ver(ver_id=model_service.model_version_id)
    model_repo = get_model_repo_by_id_or_name(space_id, repo_id=model_version.model_repo_id)
    host_url, api_paths = get_model_service_url(model_repo, model_version, model_service)
    if model_service.status == TaskStatusEnum.Running:
        setattr(model_service, "host_url", host_url)
        setattr(model_service, "health_url", host_url + api_paths[0]["path"])
    else:
        setattr(model_service, "host_url", "")
        setattr(model_service, "health_url", "")

    # 获取模版文件
    template_code = get_model_service_template_code(model_service)
    setattr(model_service, "api_paths", api_paths)
    setattr(model_service, "template_code", template_code)

    return model_service


def cancel_model_service_view(space_id, model_service_id):
    """取消模型推理服务排队"""
    model_service = get_model_service_detail(space_id, model_service_id)
    cancel_schedule_task_status(model_service.id)
    return {}, 200


def restart_model_service_view(space_id, model_service_id):
    """重启模型推理服务"""
    model_service = get_model_service_detail(space_id, model_service_id)
    restart_schedule_task_status(model_service.id)
    return {}, 200


def stop_model_service_view(space_id, model_service_id):
    """终止模型推理服务"""
    model_service = get_model_service_detail(space_id, model_service_id)
    stop_schedule_task_status(model_service.id)
    return {}, 200


def delete_model_server_view(space_id, model_service_id):
    """删除模型推理服务详情"""
    delete_model_server_by_id(space_id, model_service_id)
    return {}, 200


def get_model_service_version_pods_view(space_id, model_service_id):
    """
    获取模型服务的pod列表
    """
    model_service = get_model_service_detail(space_id, model_service_id)
    return get_model_service_task_pod(model_service)


def get_model_service_pod_container_log_view(space_id, model_service_id, pod_name, container_name):
    """
    function: 获取pod对应容器日志
    """
    model_service = get_model_service_detail(space_id, model_service_id)
    return get_model_service_task_container_log(model_service, pod_name, container_name)
