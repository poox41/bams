import json
import logging
import os
import time
import base64
from uuid import uuid4
import uuid
from app.annotation.service import listdir_nohidden
from app.auth.auth import require_space_member
from flask import request, g
from flask_babel import lazy_gettext as gettext
from app.blob.service import gen_download_file_url

from app.config.common import config
from app.datasets.service import get_dataset
from app.k8s_client.k8s_client import get_pod_by_label, get_pod_log
from app.model_repo.ai_framework import create_model_repo_svc
from app.model_repo.model_compress import list_job_pod
from app.model_repo.model_settings import (
    IMG_Detect__Net,
    PyTorch__IMG_Classification__Net,
    TensorFlow__IMG_Classification__Net,
)
from app.model_repo.model_workbench import (
    get_model_repository_version,
    get_framework_by_name,
    delete_model_repo_workbench,
)
from app.model_repo.models import (
    AIModelTypeEnum,
    CompressVerCodeFrom,
    ModelCompressVersionModel,
    ModelPredictServingModel,
    ModelPredictType,
    ModelRepoVersionModel,
    ModelRepoWSEnum,
    ModelRepositoryModel,
    ModelUploadFileEnum,
    PTModelFileTypeEnum,
)
from app.model_repo.predict import (
    create_predict_deployment,
    create_predict_server,
    delete_predict_server_by_id,
    get_predict_proxy_url,
    get_predict_server_by_id,
)
from app.model_repo.service import (
    create_model_compress_version,
    delete_model_compress_version,
    delete_model_repo,
    get_compress_task_containerLog,
    get_compress_task_pod,
    get_model_repo_version_detail,
    get_model_version_labels_content,
    get_model_version_setting_content,
    list_all_model_repo_record,
    list_model_compress_version,
    list_model_repo_record,
    list_model_repo_version_record,
    list_model_version_by_repo_id_or_name,
    update_compress_version_status,
    stat_model_repo_version_record,
    stat_model_repo_day_version_record
)

from app.model_repo.utils import (
    get_compress_version_by_id_or_ver,
    get_model_repo_by_id_or_name,
    get_model_version_by_id_or_ver,
    get_workspace_path,
)
from app.model_repo.schema import ModelCompressVersionSchema, ModelRepoSchema, ModelRepoVersionSchema
from app.model_service.models import ModelServiceModel
from app.monitor.monitor import pod_normal_monitor
from app.scheduler.models import TaskStatusEnum
from app.scheduler.utils import cancel_schedule_task_status, restart_schedule_task_status, stop_schedule_task_status
from app.space.space import get_space_by_id
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.utils.api_exception import BadRequestException, ConflictException

LOG = logging.getLogger(__name__)


def list_model_repo_view(space_id):
    q = request.args.get("q")
    model_type = request.args.get("model_type")

    return list_model_repo_record(space_id, q, model_type)


def list_model_repo_v2_view(space_id):
    q = request.args.get("q")
    model_type = request.args.get("model_type")
    return list_model_repo_record(space_id, q, model_type)


def list_all_model_repo_view(space_id):
    return list_all_model_repo_record(space_id)


def list_model_repo_version_view(space_id, model_repo_id):
    q = request.args.get("q")
    return list_model_repo_version_record(model_repo_id, q)


def list_model_repo_version_v2_view(space_id, model_repo_id):
    q = request.args.get("q")
    return list_model_repo_version_record(model_repo_id, q)


def list_all_model_repo_version_view(space_id, model_repo_id):
    return list_model_version_by_repo_id_or_name(space_id, model_repo_id)


def search_model_file_view(space_id):
    """搜索文件"""
    model_file_type = request.args.get("model_file_type")
    search_type = request.args.get("search_type")
    ai_framework_type = request.args.get("ai_framework_type")
    train_task_id = request.args.get("train_task_id")

    svc = create_model_repo_svc(ai_framework_type)
    return svc.search_file(train_task_id, search_type, model_file_type)


def download_model_json_file_view(space_id, model_repo_id, version_id):
    """下载离线模型配置文件"""
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    ver = get_model_version_by_id_or_ver(repo_id=model_repo_id, ver_id=version_id)
    unique_key = f"{repo.space_id}_{repo.id}_{ver.id}"
    data = {
        "model_name": repo.model_name,
        "model_version": ver.model_version,
        "ai_framework_type": ver.ai_framework_type,  # ai框架，sdk根据这个字段引用对应模型推理子类加载模型
        "model_type": repo.model_type,  # 模型类型
        "model_net": repo.model_name,  # 模型网络
        "export_timestamp": int(time.time()),  # 导出时间戳
        "unique_key": base64.encodebytes(unique_key.encode("utf-8")).decode("utf-8").replace("\n", ""),
        "labels": get_model_version_labels_content(ver),  # 标签集合
        "setting": json.loads(get_model_version_setting_content(ver)),
    }
    _path = file_storage.join(config.TEMP_IMG_DIR, model_repo_id)
    file_storage.makedirs(_path, ignore_errors=True)
    filepath = file_storage.join(_path, str(uuid.uuid4()) + ".json")
    with file_storage.write(filepath) as f:
        f.write(json.dumps(data))
    return gen_download_file_url(filepath, filename="model.json")


def get_model_repo_view(space_id, model_repo_id):
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    with sqlalchemy_session() as session:
        count = session.query(ModelRepoVersionModel).filter(ModelRepoVersionModel.model_repo_id == repo.id).count()
        setattr(repo, "version_count", count)
    return repo


def get_model_repo_version_view(space_id, model_repo_id, version_id):
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    return get_model_repo_version_detail(repo, version_id)


def create_model_record_view(space_id):
    """创建模型仓库"""

    model_schema, _ = ModelRepoSchema(exclude=("id", "created_at", "updated_at")).load(request.get_json())

    # 检查model是否存在
    with sqlalchemy_session() as session:
        if (
            session.query(ModelRepositoryModel)
            .filter(
                ModelRepositoryModel.space_id == space_id, ModelRepositoryModel.model_name == model_schema["model_name"]
            )
            .first()
        ):
            raise ConflictException(
                gettext("model repository record name {} exists").format(model_schema["model_name"])
            )
        model_repo = ModelRepositoryModel(
            id=str(uuid4()),
            space_id=space_id,
            model_name=model_schema["model_name"],
            model_type=model_schema["model_type"],
            desc=model_schema["desc"],
            user_id=g.user.id,
            username=g.user.username,
        )
        repo_workspace = get_workspace_path(model_repo.id, None, ModelRepoWSEnum.ModelRepo)
        file_storage.delete(repo_workspace, ignore_errors=True)
        file_storage.makedirs(repo_workspace, ignore_errors=True)
        model_repo.model_path = repo_workspace
        session.add(model_repo)
    return {}


def update_model_record_view(space_id, repo_id):
    """修改模型仓库记录"""

    model_schema, _ = ModelRepoSchema(only=("model_name", "desc")).load(request.get_json())
    repo = get_model_repo_by_id_or_name(space_id, repo_id)
    with sqlalchemy_session() as session:
        check_repo = (
            session.query(ModelRepositoryModel)
            .filter(
                ModelRepositoryModel.space_id == space_id, ModelRepositoryModel.model_name == model_schema["model_name"]
            )
            .first()
        )
        if check_repo and check_repo.id != repo.id:
            raise ConflictException(gettext("model_name {} already exists").format(model_schema["model_name"]))
        repo.model_name = model_schema["model_name"]
        repo.desc = model_schema["desc"]
        session.add(repo)
    return model_schema


def list_support_model_net_view(space_id):
    model_type = request.args.get("model_type", AIModelTypeEnum.IMGCF)
    if model_type == AIModelTypeEnum.IMGCF:
        return {
            "tensorflow_net": TensorFlow__IMG_Classification__Net + ["自定义网络"],
            "pytorch_net": PyTorch__IMG_Classification__Net + ["自定义网络"],
        }, 200
    else:
        return {
            "tensorflow_net": IMG_Detect__Net + ["自定义网络"],
            "pytorch_net": IMG_Detect__Net + ["自定义网络"],
        }, 200


def create_model_version_view(space_id, model_repo_id):
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    version_schema, _ = ModelRepoVersionSchema(exclude=("id", "created_at", "updated_at")).load(request.get_json())

    svc = create_model_repo_svc(version_schema.get("ai_framework_type"))
    svc.create_model(repo.id, version_schema)
    return {}, 200


def update_model_record_version_view(space_id, model_repo_id, version_id):
    """修改模型仓库版本记录"""

    model_schema, _ = ModelRepoVersionSchema(only=("model_version", "desc")).load(request.get_json())
    ver = get_model_version_by_id_or_ver(repo_id=model_repo_id, ver_id=version_id)
    with sqlalchemy_session() as session:
        check_ver = (
            session.query(ModelRepoVersionModel)
            .filter(
                ModelRepoVersionModel.model_repo_id == ver.model_repo_id,
                ModelRepoVersionModel.model_version == model_schema["model_version"],
            )
            .first()
        )
        if check_ver and check_ver.id != ver.id:
            raise ConflictException(
                gettext("model version name {} already exists").format(model_schema["model_version"])
            )
        ver.model_version = model_schema["model_version"]
        ver.desc = model_schema["desc"]
        session.add(ver)
    return {}


def reupload_model_version_file_view(space_id, model_repo_id, version_id):
    """重新上传模型相关文件"""

    file_type = request.get_json().get("file_type")
    upload_id = request.get_json().get("upload_id")

    model_version = get_model_version_by_id_or_ver(model_repo_id, version_id)
    svc = create_model_repo_svc(model_version.ai_framework_type, model_version)

    if file_type == ModelUploadFileEnum.Setting:
        model_version.setting_upload_path = None
        model_version.setting_upload_id = upload_id
        svc.confirm_setting_upload_path(svc.rename_setting_file())
    elif file_type == ModelUploadFileEnum.Tag:
        model_version.tag_upload_path = None
        model_version.tag_upload_id = upload_id
        svc.confirm_tag_upload_path(svc.rename_tag_file())
    with sqlalchemy_session() as session:
        session.add(model_version)
    return {}


def delete_model_version_view(space_id, model_repo_id, version):
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    ver = get_model_repo_version_detail(repo, version)
    # 检查是否被模型服务引用
    with sqlalchemy_session() as session:
        s = (
            session.query(ModelServiceModel)
            .filter(ModelServiceModel.space_id == space_id, ModelServiceModel.model_version_id == ver.id)
            .first()
        )
        if s:
            raise ConflictException(gettext("this model version has model service {}").format(s.name))
    svc = create_model_repo_svc(ver.ai_framework_type, ver)
    svc.delete_model()
    return {}, 200


def delete_model_repo_view(space_id, model_repo_id):
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    delete_model_repo(repo)
    return {}, 200


# 模型推理
def create_predict_server_view(space_id, model_repo_id, version_id):
    """创建推理服务"""
    container_resource_json = request.get_json().get("container_resource_json")
    model_repo = get_model_repo_by_id_or_name(space_id, repo_id=model_repo_id)
    model_ver = get_model_version_by_id_or_ver(model_repo_id, ver_id=version_id)
    if model_ver.model_file_type == PTModelFileTypeEnum.Origin:
        raise BadRequestException(gettext("pytorch model must be torchscript format"))
    name = f"{model_repo.model_name}-{model_ver.model_version}-模型推理"
    return create_predict_server(space_id, version_id, name, model_ver, container_resource_json)


def get_predict_server_status_view(space_id, model_repo_id, version_id, server_id):
    """获取模型推理服务详情"""
    model_repo = get_model_repo_by_id_or_name(space_id, repo_id=model_repo_id)
    model_version = get_model_version_by_id_or_ver(ver_id=version_id)

    predict = get_predict_server_by_id(space_id, server_id)
    if predict.status == TaskStatusEnum.Running:
        setattr(predict, "predict_url", get_predict_proxy_url(model_repo, model_version, server_id))
    else:
        setattr(predict, "predict_url", "")
    return predict


def cancel_predict_server_view(space_id, model_repo_id, version_id, server_id):
    """取消模型推理服务排队"""
    predict_server = get_predict_server_by_id(space_id, server_id)
    cancel_schedule_task_status(predict_server.id)
    return {}, 200


def restart_predict_server_view(space_id, model_repo_id, version_id, server_id):
    """重启模型推理服务"""
    predict_server = get_predict_server_by_id(space_id, server_id)
    restart_schedule_task_status(predict_server.id)
    return {}, 200


def stop_predict_server_view(space_id, model_repo_id, version_id, server_id):
    """终止模型推理服务"""
    predict_server = get_predict_server_by_id(space_id, server_id)
    stop_schedule_task_status(predict_server.id)
    return {}, 200


def delete_predict_server_view(space_id, model_repo_id, version_id, server_id):
    """删除模型推理服务详情"""
    delete_predict_server_by_id(space_id, server_id)
    return {}, 200


def get_predict_server_depends_view(space_id, server_id):
    """模型推理依赖获取"""
    predict = get_predict_server_by_id(space_id, server_id)
    label_path = file_storage.join(predict.predict_path, "models", "labels.txt")
    with file_storage.read(label_path) as f:
        labels = [i for i in f.read().split("\n") if i != ""]
    # 只返回第一个参数
    input_shape = predict.setting["input"][0]["dims"]
    input_name = predict.setting["input"][0]["name"]
    input_type = predict.setting["input"][0]["data_type"]
    output_shape = predict.setting["output"][0]["dims"]
    output_name = predict.setting["output"][0]["name"]
    output_type = predict.setting["output"][0]["data_type"]
    data = {
        "labels": labels,
        "ns": g.space.name,
        "service": f"predict-{server_id}",
        "input_shape": input_shape,
        "input_name": input_name,
        "input_type": input_type,
        "output_shape": output_shape,
        "output_name": output_name,
        "output_type": output_type,
    }
    return data, 200


def get_predict_server_depends_v2_view(space_id, server_id):
    """模型推理依赖获取"""
    predict = get_predict_server_by_id(space_id, server_id)
    ver = get_model_version_by_id_or_ver(ver_id=predict.model_version_id)
    repo = get_model_repo_by_id_or_name(space_id, ver.model_repo_id)
    label_path = file_storage.join(predict.predict_path, "models", "labels.txt")
    with file_storage.read(label_path) as f:
        labels = [i for i in f.read().split("\n") if i != ""]
    data = {
        "labels": labels,
        "ns": g.space.name,
        "service": f"predict-{server_id}",
        "ai_framework_type": ver.ai_framework_type,  # ai框架，sdk根据这个字段引用对应模型推理子类加载模型
        "model_type": repo.model_type,  # 模型类型
        "model_net": repo.model_name,  # 模型网络
        "labels": get_model_version_labels_content(ver),  # 标签集合
        "setting": json.loads(get_model_version_setting_content(ver)),
    }
    return data, 200


def get_predict_server_log_view(space_id, model_repo_id, version_id, server_id):
    """获取推理服务日志"""
    predict = get_predict_server_by_id(space_id, server_id)
    pods = get_pod_by_label("app", f"predict-{predict.id}", namespace=g.space.name)
    pod_name = None
    container_name = None
    container_log = ""
    if pods:
        pod = pods[0]
        for container in pod.spec.containers:
            pod_name = pod.metadata.name
            container_name = container.name
            break
    if pod_name:
        container_log = get_pod_log(
            namespace=g.space.name, pod_name=pod_name, container_name=container_name, log_count=10000
        )
    return {"log": container_log, "container_name": container_name}


def list_model_compress_version_view(space_id, model_repo_id):
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    return list_model_compress_version(repo)


def list_model_compress_version_all_view(space_id, model_repo_id):
    require_space_member(space_id)
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    return list_model_compress_version(repo, False)


def create_model_compress_version_view(space_id, model_repo_id):
    require_space_member(space_id)
    sc, _ = ModelCompressVersionSchema(exclude=("id", "created_at", "updated_at")).load(request.get_json())
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)

    compress_ver = ModelCompressVersionModel(
        model_repo_id=repo.id,
        compress_version=sc["compress_version"],
        comparess_source=sc["comparess_source"],
        resource=sc["resource"],
        parent_version=sc["parent_version"],
        parent_version_id=sc["parent_version_id"],
        code_from=sc.get("code_from", CompressVerCodeFrom.ParentVer),
    )

    return create_model_compress_version(repo, compress_ver, sc)


def put_model_compress_version_status_view(space_id, model_repo_id, version):
    require_space_member(space_id)
    action = request.get_json().get("action")
    ver = get_compress_version_by_id_or_ver(model_repo_id, ver=version)
    update_compress_version_status(ver, action)
    with sqlalchemy_session() as session:
        session.add(ver)
    return {}, 200


def delete_model_compress_version_view(space_id, model_repo_id, version):
    require_space_member(space_id)
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    return delete_model_compress_version(repo, version)


def get_model_compress_version_detail_view(space_id, model_repo_id, version):
    require_space_member(space_id)
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    ver = get_compress_version_by_id_or_ver(repo.id, ver=version)
    dt = get_dataset(space_id, ver.dataset_id)
    setattr(ver, "dataset_name", dt.name if dt else "")
    setattr(ver, "model_name", repo.model_name)
    return ver


def get_model_compress_version_pods_view(space_id, model_repo_id, version):
    require_space_member(space_id)
    repo = get_model_repo_by_id_or_name(space_id, model_repo_id)
    return get_compress_task_pod(repo, version)


def get_pod_container_log_view(space_id, pod_name, container_name):
    require_space_member(space_id)
    space = get_space_by_id(space_id)
    return get_compress_task_containerLog(space.name, pod_name, container_name)


def get_compress_monitor_view(space_id, model_repo_id, version):
    require_space_member(space_id)
    start = str(request.args.get("start", 0))
    end = str(request.args.get("end", 0))
    step = str(request.args.get("step", 0))
    if "0" in [start, end]:
        raise BadRequestException("end or start can not be '0'")
    if float(start) > float(end):
        raise BadRequestException("end must bigger than start")
    ver = get_compress_version_by_id_or_ver(model_repo_id, ver=version)
    pod_info = list_job_pod(ver.namespace, ver.id)
    return pod_normal_monitor(pod_info, start, end, step, ver.id)


def get_compress_result_download_view(space_id, model_repo_id, version):
    require_space_member(space_id)
    ver = get_compress_version_by_id_or_ver(model_repo_id, ver=version)
    download_url_dictionary = {"file": []}
    train_file_name_list, train_file_path_list = listdir_nohidden(ver.result_path)
    for (download_file_path, train_file_name) in zip(train_file_path_list, train_file_name_list):
        if os.path.isdir(download_file_path):
            all_name_list, all_file_list = dir_list(download_file_path, [], [])
            download_url_dictionary["file"] += [
                {"name": train_file_name, "download_url": download_file_path}
                for (train_file_name, download_file_path) in zip(all_name_list, all_file_list)
            ]
        else:
            download_url_dictionary["file"].append({"name": train_file_name, "download_url": download_file_path})
    return download_url_dictionary, 200


def stat_model_repo_version_view(space_id):
    q = request.args.get("q")
    begin_time = request.args.get("begin_time")
    end_time = request.args.get("end_time")
    model_repo_id = request.args.get("model_repo_id")
    return stat_model_repo_version_record(space_id, model_repo_id, q, begin_time, end_time)


def stat_model_repo_day_version_view():
    organization_id = request.args.get("organizationId")
    space_id = request.args.get("spaceId")
    day = request.args.get("day")

    if not day:
        raise BadRequestException(gettext("day is required"))
    return stat_model_repo_day_version_record(organization_id, space_id, day)
