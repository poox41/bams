#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/18 16:14
"""
import json
import logging
import os

from flask_babel import lazy_gettext as gettext

from app.ai_frameworks.models import Frameworks
from app.config.common import config
from app.datasets.service import get_dataset
from app.k8s_client.k8s_client import delete_from_yaml
from app.model_compress.model import ModelCompressVersion, CompressStrategyEnum, PruningModeEnum
from app.model_repo.model_compress import NoneCheck
from app.model_repo.models import ModelRepoVersionModel
from app.schedule.models import JobModel, JobTypeEnum
from app.settings.settings import get_setting_by_type_and_key
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, NotFoundException

LOG = logging.getLogger(__name__)


def sparse_args(args, args_list):
    args_list.append("--st")

    args_list.append("--sr")
    if not args["sr"]:
        raise BadRequestException(gettext("sr can't be None"))
    args_list.append(args["sr"])

    if not args["weights"]:
        raise BadRequestException(gettext("weights can't be None"))

    args_list.append("--cfg")
    if not args["cfg"]:
        raise BadRequestException(gettext("cfg can't be None"))
    args_list.append(args["cfg"])

    if not args["dataset_id"]:
        raise BadRequestException(gettext("dataset_id can't be None"))

    if not args["optimizer"]:
        raise BadRequestException(gettext("optimizer can't be None"))
    args_list.append("--adam")

    if not args["epochs"]:
        raise BadRequestException(gettext("epochs can't be None"))
    args_list.append("--epochs")
    args_list.append(args["epochs"])


def prune_args(args, args_list):
    if not args["weights"]:
        raise BadRequestException(gettext("weights can't be None"))

    args_list.append("--cfg")
    if not args["cfg"]:
        raise BadRequestException(gettext("cfg can't be None"))
    args_list.append(args["cfg"])

    if not args["dataset_id"]:
        raise BadRequestException(gettext("dataset_id can't be None"))

    if not args["percent"]:
        raise BadRequestException(gettext("percent can't be None"))
    args_list.append("--percent")
    args_list.append(args["percent"])


def fine_tuning_args(args, args_list):
    if not args["weights"]:
        raise BadRequestException(gettext("weights can't be None"))

    if not args["optimizer"]:
        raise BadRequestException(gettext("optimizer can't be None"))
    args_list.append("--adam")

    if not args["epochs"]:
        raise BadRequestException(gettext("epochs can't be None"))
    args_list.append("--epochs")
    args_list.append(args["epochs"])


class Pruning(object):
    """"""


class Distilling(object):
    """"""


def distill_args(args, args_list, project_id, ver_id):
    """
    function：蒸馏参数处理
    """
    if ("weights" or "epochs" or "dataset_id" or "cfg" or "temperature") not in args:
        raise BadRequestException(gettext("parameter can't be None"))

    args_list.append("--epochs")
    args_list.append(args["epochs"])

    args_list.append("--cfg")
    args_list.append(args["cfg"])

    args_list.append("--temperature")
    args_list.append(args["temperature"])

    # t_weights = args["t_weights"]

    # 拷贝教师模型到模型工作区
    # model_workspace = f"/workspace/compress/{project_id}/version/{ver_id}/model"
    # with sqlalchemy_session() as session:
    #     repo_ver = session.query(ModelRepoVersionModel).filter(ModelRepoVersionModel.id == t_weights).first()
    # file_storage.copy(
    #     file_storage.join(repo_ver.model_ver_path, "model.pt"), file_storage.join(model_workspace, "teacher.pt")
    # )


def convert_compress_job_data(dataset_file_path, model_compress: ModelCompressVersion, ai_framework_id):
    """
    将模型压缩数据转换为调度服务创建资源需要的数据格式
    """
    job_json = {"containers": []}

    # 任务容器资源要求
    container_config_data = model_compress.container_resource_json
    yolov5s = get_setting_by_type_and_key("Pretraining_Model_Yolov5", "yolov5s")
    # 配置挂载卷
    job_json["volumes"] = [
        # 脚本路径
        {"host_path": "/nfs/dap/data/.compress/yolov5/script", "name": "compress"},
        # 预训练模型
        {"host_path": file_storage.dirname(yolov5s.config_value), "name": "pretrain"},
        # 数据集
        {"host_path": file_storage.path_hijack(dataset_file_path), "name": "dataset"},
        # 代码
        {"host_path": file_storage.path_hijack(model_compress.code_path), "name": "code"},
        # 模型
        {"host_path": file_storage.path_hijack(model_compress.model_path), "name": "model"},
        # 结果
        {"host_path": file_storage.path_hijack(model_compress.result_path), "name": "result"},
    ]
    job_json["restartPolicy"] = "Never"
    # 配置容器配置(单容器)
    container_config = {}
    # 挂载载容器中的路径
    # 容器的启动命令参数列表

    # # 转移到参数 路径 + 调整参数
    # container_config["args"] = [mount_path, enhancement_task.enhanced_parameters]
    # 环境变量
    # 镜像 暂定
    print(ai_framework_id)
    from app.ai_frameworks.service import get_framework_by_id

    framework_info = get_framework_by_id(ai_framework_id)
    framework_parameter = framework_info.parameter
    container_config["image"] = framework_parameter.get("cpu_image")
    if container_config_data["gpu"] > 0:
        container_config["image"] = framework_parameter.get("gpu_image")

    container_config["imagePullPolicy"] = "Always"
    container_config["work_dir"] = "/workspace/compress"
    container_config["name"] = "compress-work"
    container_config["commands"] = ["python3"]
    args_list = list()
    args_list.append("main.py")
    args_list.append("--strategy")
    args_list.append(model_compress.strategy)
    # 剪枝操作需要指定启动参数
    if model_compress.strategy == CompressStrategyEnum.Pruning:
        args = model_compress.compress_parameter
        args_list.append("--mode")
        # 稀疏化
        if args["mode"] == PruningModeEnum.Sparse:
            args_list.append(PruningModeEnum.Sparse)
            sparse_args(args, args_list)
        # 剪枝
        elif args["mode"] == PruningModeEnum.Prune:
            args_list.append(PruningModeEnum.Prune)
            prune_args(args, args_list)
        # 微调
        elif args["mode"] == PruningModeEnum.FineTuning:
            args_list.append(PruningModeEnum.FineTuning)
            fine_tuning_args(args, args_list)
        else:
            raise NotFoundException(gettext("mode {} not found").format(args["mode"]))
    elif model_compress.strategy == CompressStrategyEnum.Distilling:
        args = model_compress.compress_parameter
        distill_args(args, args_list, model_compress.compress_project_id, model_compress.id)

    container_config["args"] = args_list
    # 挂载卷
    container_config["mounts"] = [
        # 挂载训练代码
        {"mount_path": "/workspace/code", "name": "code"},
        # 挂载临时图片目录
        {"mount_path": "/workspace/model", "name": "model"},
        {"mount_path": "/workspace/result", "name": "result"},
        {"mount_path": "/workspace/dataset", "name": "dataset"},
        {"mount_path": "/workspace/compress", "name": "compress"},
        {"mount_path": "/workspace/pretrain", "name": "pretrain"}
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
    container_config["ports"] = [2222]
    job_json["containers"].append(container_config)
    # 配置job_id
    job_json["job_id"] = f"compress_{model_compress.id}"
    # 配置meta_info
    job_json["meta_info"] = {"namespace": f"{model_compress.space.name}", "task_id": model_compress.id}
    job_json["enable_service"] = False
    job_json["service_info"] = None

    return job_json


def get_compress_version_by_id_or_ver(compress_id="", ver_id="", ver="") -> ModelCompressVersion:
    """
    function: 通过仓库记录id和版本id获取模型压缩版本
    """
    if not ver_id and not ver:
        raise BadRequestException("need id or version")
    with sqlalchemy_session() as session:
        q = session.query(ModelCompressVersion)
        if compress_id:
            q = q.filter(ModelCompressVersion.compress_project_id == compress_id)
        if ver_id:
            q = q.filter(ModelCompressVersion.id == ver_id)
        if ver:
            q = q.filter(ModelCompressVersion.compress_version == ver)
        q = q.first()
    if not q:
        LOG.error("can not found model compress version %s %s %s" % (compress_id, ver_id, ver))
        raise NotFoundException(gettext("can not found model compress version"))
    return q


def check_compress_algorithm(ai_algorithm):
    """检查压缩算法是否存在"""
    if not os.path.join(config.COMPRESS_TOOL_DIR, ai_algorithm):
        raise BadRequestException(gettext("get compress algorithm workspace {} failed").format(ai_algorithm))


def delete_compress_job(namespace: str, compressVer: ModelCompressVersion):
    """删除压缩任务

    Args:
        namespace (str): [description]
        compressVer (ModelCompressVersionModel): [description]
    """
    # 从job表中获取yaml
    with sqlalchemy_session() as session:
        job_yaml = (
            session.query(JobModel)
            .filter(JobModel.job_type == JobTypeEnum.Compress, JobModel.training_id == compressVer.id)
            .first()
        )
        if not job_yaml:
            return
    try:
        delete_from_yaml(job_yaml.resource_yamls)
    except Exception as e:
        # 不存在的pod不做删除
        if "not found" in str(e):
            return
        else:
            raise e


def get_framework_by_name(name, gpu_num):
    """通过框架名和gpu数获取镜像

    Args:
        name ([type]): 框架名
        gpu_num ([type]): gpu个数，0 "0" "None" "" 代表不使用gpu

    Raises:
        BadRequestException: 找不到记录

    Returns:
        image: 镜像
    """
    with sqlalchemy_session() as session:
        q = session.query(Frameworks).filter(Frameworks.name == name).first()
        if not q:
            raise BadRequestException(gettext("framework {} not found").format(name))
        image = q.parameter["cpu_image"] if gpu_num in NoneCheck else q.parameter["image"]
    return image


def get_framework_by_id(id, gpu_num):
    """通过框架名和gpu数获取镜像

    Args:
        name ([type]): 框架名
        gpu_num ([type]): gpu个数，0 "0" "None" "" 代表不使用gpu

    Raises:
        BadRequestException: 找不到记录

    Returns:
        image: 镜像
    """
    with sqlalchemy_session() as session:
        q = session.query(Frameworks).filter(Frameworks.id == id).first()
        if not q:
            raise BadRequestException(gettext("framework {} not found").format(id))
        image = q.parameter["cpu_image"] if gpu_num in NoneCheck else q.parameter["image"]
    return image


def get_compress_result_json(result_path):
    """
    提取result_json文件
    return precision(精确度)，accuracy(准确度)
    """
    try:
        with file_storage.read(file_storage.join(result_path, "result.json"), "r") as f:
            data = json.load(f)
            LOG.info("get train result.json {}".format(str(data)))
            precision = data.get("precision")
            accuracy = data.get("accuracy")
            compression = data.get("compression")
            return (
                precision if precision else None,
                accuracy if accuracy else None,
                compression if compression else None,
            )
    except Exception as e:
        LOG.error("parse train result.json failed {}".format(str(e)))
    return None, None, None
