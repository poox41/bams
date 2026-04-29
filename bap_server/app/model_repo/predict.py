import functools
import json
import logging
from typing import List
import uuid
from amqp import NotFound

from flask import g
from app.ai_frameworks.service import LOG
from app.config.common import config
from app.model_repo.ai_framework import create_model_repo_svc
from app.model_repo.model_settings import TensorDataType, check_model_setting
from app.model_repo.models import (
    AIFrameWorkTypeEnum,
    AIModelTypeEnum,
    ModelPredictServingModel,
    ModelPredictType,
    ModelRepoVersionModel,
)
from app.model_repo.utils import get_model_version_by_id_or_ver
from app.scheduler.models import TaskStatusEnum, TaskTypeEnum
from app.scheduler.utils import create_schedule_task, delete_schedule_task_status, get_schedule_task_status_v2
from app.storage.database import sqlalchemy_query, sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, NotFoundException
from flask_babel import lazy_gettext as gettext


PREDICT_PATH = "/predict"


LOG = logging.getLogger(__name__)


def get_model_predict_server_host():
    """获取模型推理服务地址"""
    return ""


def get_predict_image_by_ai_framework(framework_type):
    """通过ai框架类型获取推理镜像"""
    if framework_type == AIFrameWorkTypeEnum.PT:
        return config.REGISTRY + ""


def get_predict_proxy_url(model_repo, model_version, server_id):
    """获取推理代理路由"""
    if model_repo.model_type == AIModelTypeEnum.IMGDetect:
        if model_version.model_net == "YoloV5":
            url = f"/predict_proxy/predictor/yolov5/spaces/{model_repo.space_id}/server/{server_id}/infer"
        else:
            url = f"/predict_proxy/predictor/yolov5/spaces/{model_repo.space_id}/server/{server_id}/infer"
    elif model_repo.model_type == AIModelTypeEnum.IMGCF:
        url = f"/predict_proxy/predictor/img_classfication/spaces/{model_repo.space_id}/server/{server_id}/infer"
    else:
        return ""
    return url


def get_predict_server_by_id(space_id, predict_server_id, need_status=True):
    """获取推理服务"""
    with sqlalchemy_query() as session:
        predict = (
            session.query(ModelPredictServingModel)
            .filter(ModelPredictServingModel.id == predict_server_id, ModelPredictServingModel.space_id == space_id)
            .first()
        )
        if not predict:
            raise NotFoundException(gettext("not found model the record"))
    if need_status:
        status, msg = get_schedule_task_status_v2(TaskTypeEnum.PredictServer, predict_server_id)
        setattr(predict, "status", status)
        setattr(predict, "msg", msg)
    return predict


def get_predict_server_by_project_id(space_id, project_id, need_status=True):
    """通过project_id来获取推理服务地址"""
    with sqlalchemy_query() as session:
        # 取最近一条记录
        predict = (
            session.query(ModelPredictServingModel)
            .filter(ModelPredictServingModel.project_id == project_id, ModelPredictServingModel.space_id == space_id)
            .order_by(ModelPredictServingModel.created_at.desc())
            .first()
        )
        if not predict:
            return None
    if need_status:
        status, msg = get_schedule_task_status_v2(TaskTypeEnum.PredictServer, predict.id)
        setattr(predict, "status", status)
        setattr(predict, "msg", msg)
    return predict


def delete_predict_server_by_id(space_id, server_id):
    """删除推理服务"""
    with sqlalchemy_session() as session:
        # 物理删除
        predict = (
            session.query(ModelPredictServingModel)
            .filter(ModelPredictServingModel.space_id == space_id, ModelPredictServingModel.id == server_id)
            .first()
        )

        if predict:
            session.delete(predict)
            file_storage.delete(predict.predict_path, ignore_errors=True)
        delete_schedule_task_status(predict.id)
    return


def create_predict_server(space_id, project_id, name, model_ver, container_resource_json):
    """创建推理服务

    Args:
        space_id: 项目组id
        project_id: 关联id（模型推理是模型版本id， 模型服务是服务记录id）
        name: 推理服务名称
        model_ver: 模型版本ORM对象
        container_resource_json (dict): gpu(张)、cpu(core)、内存(Gi)
    """
    with sqlalchemy_session() as session:
        predict_server = ModelPredictServingModel(
            id=str(uuid.uuid4()),
            name=name,
            space_id=space_id,
            project_id=project_id,  # 模型推理服务的project_id为模型版本id
            model_version_id=model_ver.id,
            user_id=g.user.id,
            username=g.user.username,
            container_resource_json=container_resource_json,
            predict_framework=ModelPredictType.TritonAMD64,
        )
        # 通过unique判断重复
        session.add(predict_server)

        # 前置处理
        svc = create_model_repo_svc(model_ver.ai_framework_type, obj=model_ver)
        svc.triton_preprocess_create_predict(predict_server)

        create_predict_deployment(predict_server, model_ver)
        session.add(predict_server)
    return predict_server


def clear_predict_path_wrap(func):
    """清理创建失败推理服务路径"""

    @functools.wraps(func)
    def wrap(predict_server: ModelPredictServingModel, *args):
        try:
            return func(predict_server, *args)
        except Exception as e:
            LOG.exception(e)
            file_storage.delete(predict_server.predict_path, ignore_errors=True)
            raise e

    return wrap


def _get_predict_framework_command(model_ver: ModelPredictServingModel):
    """获取推理框架command"""
    if model_ver.predict_framework == ModelPredictType.TritonAMD64:
        command = ["tritonserver"]
        args = ["--model-repository=/models"]
    else:
        raise RuntimeError("not support predict framework")
    return command, args


@clear_predict_path_wrap
def create_predict_deployment(predict_server: ModelPredictServingModel, model_ver: ModelRepoVersionModel):
    """创建推理服务deployment, 暂时只支持triton"""

    tmpl = {
        "enable_service": True,
        "replicas": 1,
        "name": "predict-" + predict_server.id,
        "meta_info": {"callback_url": "", "namespace": g.space.name, "task_id": predict_server.id},
        "service_info": {"port": [8000], "target_port": [8000], "service_name": f"predict-{predict_server.id}"},
    }

    container = {}

    # 组装args
    container["commands"], container["args"] = _get_predict_framework_command(predict_server)
    container["ports"] = [8000]
    container["name"] = "predict"

    # 组装资源配置
    container["resource"] = {
        "limit": {
            "cpu": int(predict_server.container_resource_json["cpu"] * 1000),
            "memory": int(predict_server.container_resource_json["memory"] * 1024),
            "gpu": predict_server.container_resource_json.get("gpu", 0),
        },
        "request": {
            "cpu": int(predict_server.container_resource_json["cpu"] * 1000),
            "memory": int(predict_server.container_resource_json["memory"] * 1024),
            "gpu": predict_server.container_resource_json.get("gpu", 0),
        },
    }

    # 组装容器mounts
    container["mounts"] = []
    container["mounts"].append({"name": "model", "mount_path": "/models"})

    # 处理镜像
    container["image"] = config.REGISTRY + "triton:1.0"

    tmpl["containers"] = [container]
    tmpl["enable_service"] = True

    tmpl["volumes"] = []
    tmpl["volumes"].append({"name": "model", "host_path": file_storage.path_hijack(predict_server.predict_path)})
    res = create_schedule_task(TaskTypeEnum.PredictServer, tmpl, predict_server.name)

    setattr(predict_server, "predict_server_status", res)
    return predict_server
