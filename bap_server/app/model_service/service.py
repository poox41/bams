import json
from uuid import uuid4

from flask import g
from flask_babel import lazy_gettext as gettext
from copy import deepcopy
from app.config.common import config
from app.k8s_client.k8s_client import get_pod_by_label, get_pod_log
from app.model_repo.ai_framework import create_model_repo_svc
from app.model_repo.models import ModelPredictType, ModelRepoVersionModel
from app.model_repo.predict import clear_predict_path_wrap
from app.model_service.models import ModelServiceModel, ModelServiceTypeEnum
from app.scheduler.models import TaskTypeEnum
from app.scheduler.utils import (
    get_schedule_task_status_v2,
    create_schedule_task,
    delete_schedule_task_status,
)
from app.space.space import get_space
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import NotFoundException, BadRequestException
from app.utils.common import PaginationHandler


def list_model_service(space_id, q, need_pagination=True, need_status=True):
    """
    获取model_service列表数据
    """
    with sqlalchemy_session() as session:
        model_service_obj = session.query(ModelServiceModel).filter(ModelServiceModel.space_id == space_id)
        if q:
            model_service_obj = model_service_obj.filter(
                ModelServiceModel.name.ilike("%{}%".format(q.replace("%", "\%")))
            )
        model_service = model_service_obj.all()
    if need_status:
        for service in model_service:
            status, msg = get_schedule_task_status_v2(TaskTypeEnum.Service, service.id)
            setattr(service, "status", status)
            setattr(service, "msg", msg)
    if need_pagination:
        model_service = PaginationHandler(model_service)
    return model_service


def create_model_service(space_id, model_service_schema, model_ver):
    """
    创建模型服务
    Args:
        space_id: 项目组id
        project_id: 关联id（模型推理是模型版本id， 模型服务是服务记录id）
        name: 推理服务名称
        model_ver: 模型版本ORM对象
    """
    with sqlalchemy_session() as session:
        server_id = str(uuid4())
        model_service = ModelServiceModel(
            id=server_id,
            name=model_service_schema["name"],
            space_id=space_id,
            model_version_id=model_ver.id,
            model_repo_id=model_ver.model_repo_id,
            user_id=g.user.id,
            username=g.user.username,
            predict_framework=model_service_schema.get("predict_framework")
            if model_service_schema.get("predict_framework")
            else ModelPredictType.TritonAMD64,
            service_type=model_service_schema.get("service_type")
            if model_service_schema.get("service_type")
            else ModelServiceTypeEnum.Local,
            description=model_service_schema["description"],
        )
        # 前置处理
        svc = create_model_repo_svc(model_ver.ai_framework_type, obj=model_ver)
        svc.triton_preprocess_create_predict(model_service)
        session.add(model_service)
        session.flush()
    return model_service


def check_model_service(name):
    with sqlalchemy_session() as session:
        model_service = session.query(ModelServiceModel).filter(ModelServiceModel.name == name).first()
        if model_service:
            raise BadRequestException(gettext("model service name already exists"))
        return


def create_model_service_workspace(sspace_id, model_service: ModelServiceModel, model_ver: ModelRepoVersionModel):
    """
    创建模型服务deploy
    Args:
        space_id: 项目组id
        model_ver: 模型版本ORM对象
        model_service : 模型服务ORM对象
    """
    with sqlalchemy_session() as session:
        model_service = create_model_service_deployment(model_service, model_ver)
        session.add(model_service)
        session.flush()
    return model_service


def _get_model_service_framework_command(model_service: ModelServiceModel):
    """获取推理框架command"""
    if model_service.predict_framework in (ModelPredictType.TritonARM64, ModelPredictType.TritonAMD64):
        command = ["/opt/tritonserver/bin/tritonserver"]
        args = ["--model-repository=/models"]
    elif model_service.predict_framework in (ModelPredictType.TritonDceARM64, ModelPredictType.TritonDceAMD64):
        command = ["python3"]
        args = ["dap_server.py"]
    else:
        raise RuntimeError("not support predict framework")
    return command, args


@clear_predict_path_wrap
def create_model_service_deployment(model_service: ModelServiceModel, model_ver: ModelRepoVersionModel):
    """创建推理服务deployment, 暂时只支持triton"""

    tmpl = {
        "enable_service": True,
        "replicas": 1,
        "name": "modelserver-" + model_service.id,
        "meta_info": {"callback_url": "", "namespace": g.space.name, "task_id": model_service.id},
        "service_info": {
            "port": [8000],
            "target_port": [8000],
            "service_name": f"predict-{model_service.id}",
        },
    }

    container = {}

    # 组装args
    container["commands"], container["args"] = _get_model_service_framework_command(model_service)
    container["ports"] = [8000]
    container["name"] = "modelserver"

    # 组装资源配置
    container["resource"] = {
        "limit": {
            "cpu": int(model_service.container_resource_json["cpu"] * 1000),
            "memory": int(model_service.container_resource_json["memory"] * 1024),
            "gpu": model_service.container_resource_json.get("gpu", 0),
        },
        "request": {
            "cpu": int(model_service.container_resource_json["cpu"] * 1000),
            "memory": int(model_service.container_resource_json["memory"] * 1024),
            "gpu": model_service.container_resource_json.get("gpu", 0),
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
    tmpl["volumes"].append({"name": "model", "host_path": file_storage.path_hijack(model_service.predict_path)})
    res = create_schedule_task(TaskTypeEnum.Service, tmpl, model_service.name)

    setattr(model_service, "status", res)
    return model_service


def get_model_service_detail(space_id, model_service_id, need_status=True):
    """
    模型服务详情
    """
    with sqlalchemy_session() as session:
        model_service = (
            session.query(ModelServiceModel)
            .filter(ModelServiceModel.space_id == space_id, ModelServiceModel.id == model_service_id)
            .first()
        )
        if not model_service:
            raise NotFoundException(gettext("not found model service the record"))
    if need_status:
        status, msg = get_schedule_task_status_v2(TaskTypeEnum.Service, model_service_id)
        setattr(model_service, "status", status)
        setattr(model_service, "msg", msg)

    return model_service


def add_model_service_resource(space_id, model_service_id, container_resource_json: dict):
    """
    模型服务详情
    """
    with sqlalchemy_session() as session:
        model_service = (
            session.query(ModelServiceModel)
            .filter(ModelServiceModel.space_id == space_id, ModelServiceModel.id == model_service_id)
            .first()
        )
        if not model_service:
            raise NotFoundException(gettext("not found model service the record"))
        model_service.container_resource_json = container_resource_json
        session.add(model_service)
        session.flush()
    return model_service


def get_model_service_template_code(model_service):
    """
    获取示例代码
    """
    template_code = """
    import requests
    import cv2
    import numpy as np


    def triton_to_np_dtype(dtype):
        if dtype == "BOOL":
            return bool
        elif dtype == "INT8":
            return np.int8
        elif dtype == "INT16":
            return np.int16
        elif dtype == "INT32":
            return np.int32
        elif dtype == "INT64":
            return np.int64
        elif dtype == "UINT8":
            return np.uint8
        elif dtype == "UINT16":
            return np.uint16
        elif dtype == "UINT32":
            return np.uint32
        elif dtype == "UINT64":
            return np.uint64
        elif dtype == "FP16":
            return np.float16
        elif dtype == "FP32":
            return np.float32
        elif dtype == "FP64":
            return np.float64
        elif dtype == "BYTES":
            return np.object_
        return None


    def parse(output):
        datatype = output["datatype"]
        np_array = np.array(output["data"], dtype=triton_to_np_dtype(datatype))
        np_array = np_array.reshape(output["shape"])
        return np_array


    def softmax(x):
        f_x = np.exp(x) / np.sum(np.exp(x))
        return f_x


    img = cv2.imread("xxx/a.jpg", cv2.IMREAD_COLOR)
    img = cv2.resize(img, (224, 224))
    img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, to 3x416x416
    inputs = np.zeros([1, 3, 224, 224])
    inputs[0, :, :, :] = img

    host = "{{host}}"

    data = {
        "id": "1",
        "inputs": [
            {
                "name": "INPUT__0",
                "datatype": "FP32",  # 类型
                "shape": [1, 3, 224, 224],  # 张量形状，这里代表是一张3通道 width 224 heigh 224的 图片
                "data": inputs.tolist(),  # 图片内容转换成张量再转换成数组例如 a.numpy().tolist()
            }
        ],
        "outputs": [{"name": "OUTPUT__0"}],  # 分类检测支持该参数， 返回TOP N的预测标签个数
    }

    headers = {"Content-Type": "application/json"}

    res = requests.post("{}/v2/models/models/versions/1/infer".format(host), headers=headers, json=data)
    print(res.text)
    a = parse(res.json()["outputs"][0])
    print(softmax(a))
    """
    return template_code


def get_model_service_url(model_repo, model_version, model_service):
    space = get_space(model_service.space_id)
    host_url = f"http://{config.DAP_SYSTEM_HOST}/predict_{space.name}_{model_service.id}"
    """获取模型服务路由"""
    metadata_response = {
        "name": "test",
        "versions": ["1"],
        "platform": "pytorch_libtorch",
        "inputs": [{"name": "INPUT__0", "datatype": "FP32", "shape": [1, 3, 224, 224]}],
        "outputs": [{"name": "OUTPUT__0", "datatype": "FP32", "shape": [4519]}],
    }
    metadata_response_explain = {
        "name": "模型名称",
        "versions": "模型版本",
        "platform": "模型框架",
        "inputs": [{"name": "张量的名称", "datatype": "张量元素的数据类型", "shape": "张量的形状"}],
        "outputs": [{"name": "张量的名称", "datatype": "张量元素的数据类型", "shape": "张量的形状"}],
    }

    predict_service_request = {
        "id": "1",
        "inputs": [
            {
                "name": "INPUT__0",
                "datatype": "FP32",
                "shape": [1, 3, 224, 224],
                "data": [],
            }
        ],
        "outputs": [{"name": "OUTPUT__0", "parameters": {"classification": 1}}],
    }
    predict_service_request_explain = {
        "id": "此请求的标识符。可选，但如果指定，则必须在响应中返回此标识符。",
        "inputs": [
            {
                "name": "输入张量的名称",
                "datatype": "输入张量的形状。每个维度必须是可表示为无符号 64 位整数值的整数",
                "shape": "输入张量元素的数据类型",
                "data": "张量的内容",
            }
        ],
        "outputs": [{"name": "输出张量的名称", "parameters": "包含零个或多个此输出参数的对象"}],
    }
    predict_service_response = {
        "id": "1",
        "model_name": "test",
        "model_version": "1",
        "outputs": [
            {
                "name": "OUTPUT__0",
                "datatype": "BYTES",
                "shape": [2],
                "data": ["11587.829102:0", "-11826.686523:1"],
            }
        ],
    }
    predict_service_response_explain = {
        "id": "请求中给出的“id”标识符，如果有的话",
        "model_name": "用于推理的模型的名称",
        "model_version": "用于推理的特定模型版本",
        "outputs": [{"name": "输出张量的名称", "datatype": "输出张量元素的数据类型", "shape": "输出张量的形状", "data": "张量的内容"}],
    }
    api_paths = []
    parameter_temp = {"field": "", "type": "", "must": "", "describe": ""}
    api_doc_temp = {
        "title": "",
        "path": "",
        "method": "",
        "request_body": {"type": "", "Content-Type": "", "data": {}, "data_explain": {}},
        "response": {},
        "response_explain": {},
    }

    health_detect = deepcopy(api_doc_temp)
    health_detect["title"] = "健康监测"
    health_detect["path"] = "/v2/health/live"
    health_detect["method"] = "GET"
    health_detect["request_body"]["type"] = "Query"
    api_paths.append(health_detect)

    metadata = deepcopy(api_doc_temp)
    metadata["title"] = "模型元数据"
    metadata["path"] = "/v2/models/models/versions/1"
    metadata["method"] = "GET"
    metadata["request_body"]["type"] = "Query"
    metadata["response"] = metadata_response
    metadata["response_explain"] = metadata_response_explain
    api_paths.append(metadata)

    predict_service = deepcopy(api_doc_temp)
    predict_service["title"] = "模型推理"
    predict_service["path"] = "/v2/models/models/versions/1/infer"
    predict_service["method"] = "POST"
    predict_service["request_body"]["type"] = "Body"
    predict_service["request_body"]["Content-Type"] = "application/json"
    predict_service["request_body"]["data"] = predict_service_request
    predict_service["request_body"]["data_explain"] = predict_service_request_explain
    predict_service["response"] = predict_service_response
    predict_service["response_explain"] = predict_service_response_explain
    api_paths.append(predict_service)

    return host_url, api_paths


def delete_model_server_by_id(space_id, server_id):
    """删除模型服务服务"""
    with sqlalchemy_session() as session:
        # 物理删除
        model_service = (
            session.query(ModelServiceModel)
            .filter(ModelServiceModel.space_id == space_id, ModelServiceModel.id == server_id)
            .first()
        )

        if model_service:
            file_storage.delete(model_service.predict_path, ignore_errors=True)
            session.delete(model_service)
        delete_schedule_task_status(model_service.id)
    return


def get_model_service_task_pod(model_service: ModelServiceModel):
    space_name = get_space(model_service.space_id).name
    pods = get_pod_by_label("app", f"modelserver-{model_service.id}", namespace=space_name)
    model_service_ver_container_list = []
    if pods:
        for pod in pods:
            for container in pod.spec.containers:
                model_service_ver_container_list.append(
                    {"pod_name": pod.metadata.name, "container_name": container.name}
                )
    if not model_service_ver_container_list:
        return [], 200
    return model_service_ver_container_list, 200


def get_model_service_task_container_log(model_service, pod_name, container_name):
    space_name = get_space(model_service.space_id).name
    container_log = get_pod_log(namespace=space_name, pod_name=pod_name, container_name=container_name, log_count=10000)
    return {"log": container_log, "container_name": container_name}
