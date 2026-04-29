# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/28 下午7:05
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import os
import json
import logging

from app.ai_frameworks.service import get_framework_by_id
from app.utils import file_storage
from app.config.common import config

LOG = logging.getLogger(__name__)


def convert_train2job_data(train_data):
    """
    将训练任务数据转换为调度服务创建资源需要的数据格式
    """
    job_json = {"containers": []}

    # 任务容器资源要求
    container_config_data = train_data.container_resource_json

    # 配置挂载卷
    job_json["volumes"] = [
        # 训练代码目录, 需要真实目录
        {"host_path": file_storage.path_hijack(train_data.code_file_path), "name": "code"},
        # 数据集目录
        {"host_path": file_storage.path_hijack(train_data.dataset_file_path), "name": "dataset"},
        # 输出目录
        {"host_path": file_storage.path_hijack(train_data.output_result_path), "name": "result"},
        # 预训练模型挂载
        {"host_path": file_storage.path_hijack(config.PRETRAIN_MODEL_PATH), "name": "pretrain"},
    ]
    # 配置容器配置(单容器)
    container_config = {}
    # 容器的启动命令参数列表
    # 运行命令
    container_config["commands"] = [train_data.run_command.split(" ")[0]]
    container_config["args"] = train_data.run_command.split(" ")[1:]
    # 环境变量
    # 根据框架和gpu需求选择对应镜像
    framework_info = get_framework_by_id(train_data.framework_id)
    framework_parameter = framework_info.parameter
    container_config["image"] = framework_parameter.get("cpu_image")
    if container_config_data["gpu"] > 0:
        container_config["image"] = framework_parameter.get("gpu_image")

    # 挂载卷
    container_config["mounts"] = [
        # 挂载训练代码
        {"mount_path": "/workspace/code", "name": "code"},
        # 挂载数据集
        {"mount_path": "/workspace/dataset", "name": "dataset"},
        # 挂载输出目录
        {"mount_path": "/workspace/result", "name": "result"},
        # 挂载预训练模型目录
        {"mount_path": "/workspace/pretrain-models", "name": "pretrain"},
    ]
    # 对可视化画布训练挂载日志目录
    if train_data.canvas_id:
        log_path = f"workspace/train/{train_data.id}/log"
        job_json["volumes"].append(
            {"host_path": file_storage.path_hijack(log_path), "name": "log"},
        )
        container_config["mounts"].append(
            {"mount_path": "/workspace/log", "name": "log"},
        )
    # 端口设置
    container_config["ports"] = [8080]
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
    container_config["work_dir"] = "/workspace/code"
    job_json["containers"].append(container_config)

    # 配置job_id
    job_json["job_id"] = f"train_{train_data.id}"
    # 配置meta_info
    job_json["meta_info"] = {"namespace": f"{train_data.space.name}", "task_id": train_data.id}
    job_json["enable_service"] = False
    job_json["service_info"] = None
    return job_json


def get_train_result_json(result_path):
    """
    提取result_json文件
    return precision(精确度)，accuracy(准确度)
    """
    try:
        with file_storage.read(os.path.join(result_path, "result.json"), "r") as f:
            data = json.load(f)
            LOG.info("get train result.json {}".format(str(data)))
            return (
                data.get("precision"),
                data.get("accuracy"),
            )
    except Exception as e:
        LOG.error("parse train result.json failed {}".format(str(e)))
    return None, None
