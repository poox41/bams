# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/10 下午3:56
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import time
from flask import g, request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import get_current_user
from app.space.space import get_space
from app.k8s_client.k8s_client import get_pod_by_label
from app.storage.database import sqlalchemy_session
from app.scheduler.models import TaskStatusEnum
from app.utils.api_exception import NotFoundException, BadRequestException

from app.trains_dev.service import (
    list_trains,
    create_train,
    get_train,
    delete_train,
    stop_train,
    config_train,
    cancel_waiting_train,
    list_trains_all,
    get_pods_container_logs,
)
from app.trains_dev.schema import TrainSchema, CreateTrainSchema, ContainerResourceSchema, TrainLogsSchema


def list_trains_view(space_id):
    """
    function 训练列表
    """
    current_user = get_current_user()
    user_id = current_user.id
    keyword = request.args.get("keyword")
    project_type = request.args.get("project_type")

    trains = list_trains(space_id, user_id, keyword, project_type)
    if not trains:
        return {}, 200
    return trains


def list_trains_all_view(space_id):
    """
    function: 训练列表: 不分页  给模型仓库导入使用
    """
    keyword = request.args.get("keyword")

    trains = list_trains_all(space_id, keyword)
    if not trains:
        return {}, 200
    return trains


def create_train_view(space_id):
    """
    function 创建训练
    """
    current_user = get_current_user()
    user_id = current_user.id
    user_name = current_user.name
    train_data, _ = CreateTrainSchema().load(request.get_json())
    train_data["user_id"] = user_id
    train_data["username"] = user_name
    return create_train(space_id, train_data)


def config_train_view(space_id, train_id):
    """
    function: 配置训练任务资源
    """
    config_data, _ = ContainerResourceSchema().load(request.get_json())
    return config_train(space_id, train_id, config_data)


#
# def start_train_view(space_id, train_id):
#     """
#     function:
#     """
#     return start_train(space_id, train_id)


def get_train_view(space_id, train_id):
    """
    function: 单个训练详情
    """
    train = get_train(train_id, space_id=space_id)
    if not train:
        raise NotFoundException(gettext("trains with id {} does not exists").format(train_id))

    # 调用详情接口时计算当前任务的运行时间
    with sqlalchemy_session() as session:
        # 只处理运行中的任务
        if train.running_status == TaskStatusEnum.Running:
            train.running_time = int(time.time() - float(train.start_time) if train.start_time else 0)
            session.add(train)
            session.flush()

    return TrainSchema().dump(train).data, 200


def delete_train_view(space_id, train_id):
    """
    function: 删除单个任务
    """
    return delete_train(space_id, train_id)


def stop_train_view(space_id, train_id):
    """
    function: 终止单个任务
    """
    return stop_train(space_id, train_id)


def cancel_waiting_train_view(space_id, train_id):
    """
    function: 取消排队中的任务
    """
    return cancel_waiting_train(space_id, train_id)


def get_train_pods_list_view(space_id, train_id):
    """
    获取训练下的所有pods
    """
    train = get_train(train_id, space_id=space_id)
    if not train:
        raise NotFoundException(gettext("trains with id {} does not exists").format(train_id))
    space_name = get_space(space_id).name
    pods = get_pod_by_label("job-name", train_id, namespace=space_name)
    train_container_list = []
    if pods:
        for pod in pods:
            for container in pod.spec.containers:
                train_container_list.append({"pod_name": pod.metadata.name, "container_name": container.name})
    if not train_container_list:
        return [], 200
    return train_container_list, 200


def get_train_container_log(space_id, train_id, pod_name, container_name):
    train = get_train(train_id, space_id=space_id)
    if not train:
        raise NotFoundException(gettext("trains with id {} does not exists").format(train_id))
    pod_logs = get_pods_container_logs(train.space.name, pod_name, container_name)
    if not pod_logs:
        return [], 200
    return TrainLogsSchema().dump(pod_logs).data, 200
