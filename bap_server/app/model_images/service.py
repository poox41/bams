import base64
import json
import logging
import re
from uuid import uuid4

from flask import g
from flask_babel import lazy_gettext as gettext

from app.config.common import config
from app.k8s_client.k8s_client import get_pod_by_label, get_pod_log
from app.model_images.models import ModelImagesModel
from app.model_images.registry_client import get_registry_client
from app.model_repo.ai_framework import create_model_repo_svc
from app.model_repo.models import ModelPredictType, ModelRepoVersionModel
from app.model_repo.predict import clear_predict_path_wrap
from app.model_service.service import _get_model_service_framework_command
from app.scheduler.models import TaskTypeEnum
from app.scheduler.utils import create_schedule_task, get_schedule_task_status_v2, delete_schedule_task_status
from app.space.space import get_space
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.AESUtil import aes_decode
from app.utils.api_exception import BadRequestException, NotFoundException
from app.utils.common import PaginationHandler

LOG = logging.getLogger(__name__)


def list_model_images(space_id, q, need_pagination=True, need_status=True):
    """
    获取model_images列表数据
    """
    with sqlalchemy_session() as session:
        model_images_obj = session.query(ModelImagesModel).filter(ModelImagesModel.space_id == space_id)
        if q:
            model_images_obj = model_images_obj.filter(ModelImagesModel.name.ilike("%{}%".format(q.replace("%", "\%"))))
        model_images = model_images_obj.order_by(ModelImagesModel.created_at.desc()).all()
    if need_status:
        for image in model_images:
            status, msg = get_schedule_task_status_v2(TaskTypeEnum.Image, image.id)
            setattr(image, "status", status)
            setattr(image, "msg", msg)
    if need_pagination:
        model_images = PaginationHandler(model_images)
    return model_images


def check_model_image(space_id, name):
    with sqlalchemy_session() as session:
        model_service = (
            session.query(ModelImagesModel)
            .filter(ModelImagesModel.space_id == space_id, ModelImagesModel.name == name)
            .first()
        )
        if model_service:
            raise BadRequestException(gettext("model image task name already exists"))
        return


def check_image_name_rule(image_name, image_version):
    image_res = re.match(r"^[a-zA-Z0-9/][-a-zA-Z0-9_/]*", image_name)
    image_version = re.match(r"^[a-zA-Z0-9][-a-zA-Z0-9.]*", image_version)
    if not image_res:
        raise BadRequestException(gettext("The image name does not conform to the specification"))
    if not image_version:
        raise BadRequestException(gettext("The version does not conform to the specification"))


def write_triton_dockerfile(model_image):
    commands, args = _get_model_service_framework_command(model_image)
    cmd = commands + args
    image = config.REGISTRY.rstrip("/") + "/triton:1.0"
    dockerfile_text = f"""
FROM {image}
WORKDIR /models
COPY ./models /models/models
RUN mkdir -p /opt/share123456
RUN echo "\cp -r /models /opt/share123456 && {' '.join(cmd)}">/run/start.sh
EXPOSE 8000
EXPOSE 8001
EXPOSE 8002
CMD ["/bin/bash","/run/start.sh"]
        """
    return dockerfile_text


def write_triton_dce_dockerfile(model_image):
    commands, args = _get_model_service_framework_command(model_image)
    image = config.REGISTRY.rstrip("/") + "/triton-dce:v1.0"
    dockerfile_text = f"""
FROM {image}
WORKDIR /work
COPY ./models /work
ENV MODEL_PATH=/work/1/model.pt
ENV LABEL_PATH=/work/labels.txt
ENV PYTHONIOENCODING=utf-8
ENV LANG="en_US.UTF-8"
EXPOSE 5000
CMD ["{commands[0]}","{args[0]}"]
"""
    return dockerfile_text


def create_model_image_dockerfile(model_image):
    """
    构建镜像打包的Dockerfile
    """
    dockerfile_path = file_storage.path_hijack(file_storage.join(model_image.predict_path, "Dockerfile"))
    # TODO 按照推理框架生成dockerfile
    if model_image.predict_framework in (ModelPredictType.TritonARM64, ModelPredictType.TritonAMD64):
        dockerfile_text = write_triton_dockerfile(model_image)
    elif model_image.predict_framework in (ModelPredictType.TritonDceARM64, ModelPredictType.TritonDceAMD64):
        dockerfile_text = write_triton_dce_dockerfile(model_image)
    else:
        raise RuntimeError("not support predict framework")

    with open(dockerfile_path, "w+", encoding="utf-8") as f:
        f.write(dockerfile_text)
    return


def create_model_images(space_id, model_image_schema, model_ver):
    """
    创建模型服务
    Args:
        space_id: 项目组id
        project_id: 关联id（模型推理是模型版本id， 模型服务是服务记录id）
        name: 推理服务名称
        model_ver: 模型版本ORM对象
    """

    with sqlalchemy_session() as session:
        image_task_id = str(uuid4())
        model_image = ModelImagesModel(
            id=image_task_id,
            name=model_image_schema["name"],
            space_id=space_id,
            model_version_id=model_ver.id,
            model_repo_id=model_ver.model_repo_id,
            user_id=g.user.id,
            username=g.user.username,
            predict_framework=model_image_schema.get("predict_framework")
            if model_image_schema.get("predict_framework")
            else ModelPredictType.TritonAMD64,
            registry_url=model_image_schema["registry_url"],
            registry_username=model_image_schema["registry_username"],
            registry_password=aes_decode(model_image_schema["registry_password"]),
            image_name=model_image_schema["image_name"],
            image_version=model_image_schema["image_version"],
            description=model_image_schema["description"],
        )
        # 前置处理
        svc = create_model_repo_svc(model_ver.ai_framework_type, obj=model_ver)
        svc.triton_preprocess_create_predict(model_image)
        create_model_image_dockerfile(model_image)
        session.add(model_image)
        session.flush()
    return model_image


def add_model_images_resource(space_id, model_image_id, container_resource_json: dict):
    """
    模型服务详情
    """
    with sqlalchemy_session() as session:
        model_image = (
            session.query(ModelImagesModel)
            .filter(ModelImagesModel.space_id == space_id, ModelImagesModel.id == model_image_id)
            .first()
        )
        if not model_image:
            raise NotFoundException(gettext("not found model image task the record"))
        model_image.container_resource_json = container_resource_json
        session.add(model_image)
        session.flush()
    return model_image


def create_model_images_workspace(space_id, model_image: ModelImagesModel, model_ver: ModelRepoVersionModel):
    """
    创建模型镜像Job
    Args:
        space_id: 项目组id
        model_ver: 模型版本ORM对象
        model_image : 模型镜像ORM对象
    """
    with sqlalchemy_session() as session:
        # 创建构建镜像的Job
        model_image = create_model_images_job(model_image, model_ver)
        session.add(model_image)
        session.flush()
    return model_image


@clear_predict_path_wrap
def create_model_images_job(model_image: ModelImagesModel, model_ver: ModelRepoVersionModel):
    """创建镜像打包job"""
    space = get_space(model_image.space_id)
    registry_host = model_image.registry_url.replace("https://", "").replace("http://", "").split("/")[0]
    auth_bas64 = base64.b64encode(
        f"{model_image.registry_username}:{model_image.registry_password}".encode("utf-8")
    ).decode("utf-8")
    config_json_str = json.dumps({"auths": {f"{registry_host}": {"auth": auth_bas64}}})
    config_json_auth = base64.b64encode(config_json_str.encode("utf-8")).decode("utf-8")
    registry = model_image.registry_url.replace("https://", "").replace("http://", "").rstrip("/")

    image_name = model_image.image_name if model_image.image_name.startswith("/") else "/" + model_image.image_name

    job_json = {
        "containers": [],
        "job_id": f"modelimages_{model_image.id}",
        "meta_info": {"namespace": f"{space.name}", "task_id": model_image.id},
        "enable_secret": True,
        "secret_info": {
            "name": f"image-secret-{model_image.id}",
            "type": "kubernetes.io/dockerconfigjson",
            "data": {".dockerconfigjson": config_json_auth},
        },
        "enable_service": False,
        "service_info": None,
    }

    # 任务容器资源要求
    container_config_data = model_image.container_resource_json

    # 配置挂载卷

    job_json["volumes"] = [
        # 挂载镜像文件卷
        {"name": "code", "host_path": file_storage.path_hijack(model_image.predict_path)},
        # 挂载configMap卷
        {
            "name": "kaniko-secret",
            "secret": {
                "name": f"image-secret-{model_image.id}",
                "items": [{"key": ".dockerconfigjson", "path": "config.json"}],
            },
        },
    ]
    # 配置容器配置(单容器)
    container_config = {}
    # 挂载载容器中的路径

    # 参数
    container_config["args"] = [
        "--dockerfile=/app/Dockerfile",
        "--context=/app/",
        "--skip-tls-verify=true",
        "--cache=true",
        "--compressed-caching=false",
        f"--destination={registry}{image_name}:{model_image.image_version}",
    ]
    # 镜像
    container_config["image"] = config.REGISTRY.rstrip("/") + "/kaniko-executor:v1.7.0"
    container_config["imagePullPolicy"] = "Always"

    # 挂载卷
    container_config["mounts"] = [
        # 挂载镜像文件
        {"mount_path": "/app", "name": "code"},
        # 挂载dockerconfig文件文件
        {"mount_path": "/kaniko/.docker", "name": "kaniko-secret"},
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
    # 推送arm64架构配置
    if model_image.predict_framework in [ModelPredictType.TritonARM64, ModelPredictType.TritonDceARM64]:
        container_config["args"].append("--customPlatform=linux/arm64")
    # 配置工作目录
    container_config["work_dir"] = "/app"
    job_json["containers"].append(container_config)
    print(job_json)
    a = json.dumps(job_json)
    print(a)
    res = create_schedule_task(TaskTypeEnum.Image, job_json, model_image.name)

    setattr(model_image, "status", res)
    return model_image


def get_model_images_detail(space_id, model_image_id, need_status=True):
    """
    模型服务详情
    """
    with sqlalchemy_session() as session:
        model_image = (
            session.query(ModelImagesModel)
            .filter(ModelImagesModel.space_id == space_id, ModelImagesModel.id == model_image_id)
            .first()
        )
        if not model_image:
            raise NotFoundException(gettext("not found model image task the record"))
    if need_status:
        status, msg = get_schedule_task_status_v2(TaskTypeEnum.Image, model_image_id)
        setattr(model_image, "status", status)
        setattr(model_image, "msg", msg)

    return model_image


def get_model_images_task_pod(model_image: ModelImagesModel):
    space_name = get_space(model_image.space_id).name
    pods = get_pod_by_label("dap_job_id", f"modelimages_{model_image.id}", namespace=space_name)
    model_images_ver_container_list = []
    if pods:
        for pod in pods:
            for container in pod.spec.containers:
                model_images_ver_container_list.append(
                    {"pod_name": pod.metadata.name, "container_name": container.name}
                )
    if not model_images_ver_container_list:
        return [], 200
    return model_images_ver_container_list, 200


def get_model_images_task_container_log(model_image, pod_name, container_name):
    space_name = get_space(model_image.space_id).name
    container_log = get_pod_log(namespace=space_name, pod_name=pod_name, container_name=container_name, log_count=10000)
    return {"log": container_log, "container_name": container_name}


def delete_model_image_by_id(space_id, server_id):
    """删除模型镜像任务"""
    with sqlalchemy_session() as session:
        # 物理删除
        model_image = (
            session.query(ModelImagesModel)
            .filter(ModelImagesModel.space_id == space_id, ModelImagesModel.id == server_id)
            .first()
        )

        if model_image:
            file_storage.delete(model_image.predict_path, ignore_errors=True)
            session.delete(model_image)
        delete_schedule_task_status(model_image.id)
    return


def check_registry_auth(registry_url, registry_username, registry_password):
    """
    检测镜像权限
    """
    try:
        regCli = get_registry_client(registry_url, registry_username, aes_decode(registry_password))
    except Exception as e:
        LOG.error(e)
        raise BadRequestException(gettext("Parameter error"))
    resp = regCli.api_test()
    return resp
