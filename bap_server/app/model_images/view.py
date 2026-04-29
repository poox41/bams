from flask import g, request
from flask_babel import lazy_gettext as gettext

from app.model_images.registry_client import get_registry_client
from app.model_images.schema import ModelImagesSchema
from app.scheduler.models import TaskStatusEnum
from app.scheduler.utils import cancel_schedule_task_status, stop_schedule_task_status, check_resources_and_task_count
from app.utils.AESUtil import aes_decode
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.model_images.service import (
    list_model_images,
    check_model_image,
    create_model_images,
    add_model_images_resource,
    create_model_images_workspace,
    get_model_images_detail,
    get_model_images_task_pod,
    get_model_images_task_container_log,
    delete_model_image_by_id, check_registry_auth, check_image_name_rule,
)
from app.model_repo.utils import get_model_repo_by_id_or_name, get_model_version_by_id_or_ver


def list_model_images_view(space_id):
    """
    model_service列表视图函数
    """
    q = request.args.get("q")
    return list_model_images(space_id, q)


def create_model_images_view(space_id):
    """
    创建模型服务
    """
    model_image_schema, _ = ModelImagesSchema(
        only=(
            "name",
            "model_repo_id",
            "model_version_id",
            "registry_url",
            "registry_username",
            "registry_password",
            "image_name",
            "image_version",
            "predict_framework",
            "description",
        )
    ).load(request.get_json())
    # 检查名称是否存在
    check_model_image(space_id, model_image_schema["name"])
    # 检测镜像名和版本规范
    check_image_name_rule(model_image_schema["image_name"],model_image_schema["image_version"])
    model_repo_id = model_image_schema["model_repo_id"]
    version_id = model_image_schema["model_version_id"]
    registry_url = model_image_schema["registry_url"]
    registry_username = model_image_schema["registry_username"]
    registry_password = model_image_schema["registry_password"]
    model_ver = get_model_version_by_id_or_ver(model_repo_id, ver_id=version_id)
    check_registry_auth(registry_url, registry_username, registry_password)
    return create_model_images(space_id, model_image_schema, model_ver)


def create_model_images_workspace_view(space_id, model_image_id):
    """
    创建模型镜像工作台
    """
    model_service_schema, _ = ModelImagesSchema(only=("container_resource_json",)).load(request.get_json())

    container_resource_json = model_service_schema["container_resource_json"]
    # 检查剩余资源
    cpu = container_resource_json.get("cpu", 0)
    gpu = container_resource_json.get("gpu", 0)
    memory = container_resource_json.get("memory", 0)
    if cpu == gpu == memory == 0:
        raise BadRequestException(gettext("Parameter erro"))
    check_resources_and_task_count(space_id, cpu, gpu, memory)
    model_image = add_model_images_resource(space_id, model_image_id, container_resource_json)
    model_ver = get_model_version_by_id_or_ver(model_image.model_repo_id, ver_id=model_image.model_version_id)
    return create_model_images_workspace(space_id, model_image, model_ver)


def get_model_images_detail_view(space_id, model_image_id):
    """
    获取模型镜像详情
    """
    return get_model_images_detail(space_id, model_image_id)


def cancel_model_images_view(space_id, model_image_id):
    """取消模型推理服务排队"""
    model_image = get_model_images_detail(space_id, model_image_id)
    cancel_schedule_task_status(model_image.id)
    return {}, 200


def stop_model_images_view(space_id, model_image_id):
    """终止模型推理服务"""
    model_image = get_model_images_detail(space_id, model_image_id)
    stop_schedule_task_status(model_image.id)
    return {}, 200


def get_model_images_version_pods_view(space_id, model_image_id):
    """
    获取模型镜像的pod列表
    """
    model_image = get_model_images_detail(space_id, model_image_id)
    return get_model_images_task_pod(model_image)


def get_model_images_pod_container_log_view(space_id, model_image_id, pod_name, container_name):
    """
    function: 获取pod对应容器日志
    """
    model_image = get_model_images_detail(space_id, model_image_id)
    return get_model_images_task_container_log(model_image, pod_name, container_name)


def delete_model_image_view(space_id, model_image_id):
    """删除模型推理服务详情"""
    delete_model_image_by_id(space_id, model_image_id)
    return {}, 200


def check_registry_view(space_id):
    """
    创建模型服务
    """
    model_image_schema, _ = ModelImagesSchema(
        only=("name", "registry_url", "registry_username", "registry_password",)
    ).load(request.get_json())
    # 检查名称是否存在
    registry_url = model_image_schema["registry_url"]
    registry_username = model_image_schema["registry_username"]
    registry_password = model_image_schema["registry_password"]
    # 检查名称是否存在
    check_model_image(space_id, model_image_schema["name"])
    resp = check_registry_auth(registry_url, registry_username, registry_password)
    return resp


def check_modelimage_name_view(space_id):
    name = request.args.get("name")
    check_model_image(space_id, name)
    return {}, 200
