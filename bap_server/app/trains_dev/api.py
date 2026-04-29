# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/10 下午3:56
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from flask import Blueprint

from app.utils.validator import ViewFuncWarpper
from app.utils.api_exception import APIException
from app.auth.auth import check_permission
from app.utils.common import paginate_schema

from app.trains_dev.schema import (
    TrainSchema,
    ContainerResourceSchema,
    ListTrainSchema,
    CreateTrainSchema,
    MonitorSchema,
)
from app.trains_dev.view import (
    list_trains_view,
    create_train_view,
    get_train_view,
    delete_train_view,
    stop_train_view,
    config_train_view,
    cancel_waiting_train_view,
    list_trains_all_view,
    get_train_pods_list_view,
    get_train_container_log,
)

trains_dev_management = Blueprint("trains_dev_management", __name__)

trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains",
    endpoint="list_trains_dev",
    view_func=ViewFuncWarpper(
        list_trains_view,
        description="训练任务列表-分页-搜索",
        responses={"200": {"schema": paginate_schema(ListTrainSchema), "opts": {"many": True}}},
        tags=["trains_dev"],
        # check_perm={"router_name": "", "access_code": ""}
    ),
    methods=["GET"],
)

trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains/all",
    endpoint="list_trains_all_dev",
    view_func=ViewFuncWarpper(
        list_trains_all_view,
        description="训练任务列表-不分页-搜索",
        responses={"200": {"schema": ListTrainSchema, "opts": {"many": True, "only": ["id", "name"]}}},
        tags=["trains_dev"],
        # check_perm={"router_name": "", "access_code": ""}
    ),
    methods=["GET"],
)

trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains",
    endpoint="create_train",
    view_func=ViewFuncWarpper(
        create_train_view,
        description="创建训练任务",
        body=CreateTrainSchema,
        responses={
            "201": {"schema": CreateTrainSchema, "description": "添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["trains_dev"],
        audit_log=True,
        # check_perm={"router_name": "", "access_code": ""}
    ),
    methods=["POST"],
)

trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains/<train_id>/config",
    endpoint="config_train",
    view_func=ViewFuncWarpper(
        config_train_view,
        description="配置训练任务",
        body=ContainerResourceSchema,
        responses={
            "201": {"schema": TrainSchema, "description": "配置成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["trains_dev"],
        audit_log=True,
        # check_perm={"router_name": "", "access_code": ""}
    ),
    methods=["POST"],
)

trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains/<train_id>",
    view_func=ViewFuncWarpper(
        get_train_view,
        description="获取单个训练详情",
        responses={
            "200": {"schema": TrainSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["trains_dev"],
        # check_perm={"router_name": "", "access_code": ""}
    ),
    methods=["GET"],
)

trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains/<train_id>/cancel",
    view_func=ViewFuncWarpper(
        cancel_waiting_train_view,
        description="取消排队",
        responses={
            "200": {"schema": TrainSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["trains_dev"],
        audit_log=True,
        # check_perm={"router_name": "", "access_code": ""}
    ),
    methods=["DELETE"],
)


trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/train/<train_id>",
    view_func=ViewFuncWarpper(
        stop_train_view,
        description="终止单个训练",
        responses={
            "200": {"schema": TrainSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["trains_dev"],
        audit_log=True,
        # check_perm={"router_name": "", "access_code": ""}
    ),
    methods=["DELETE"],
)


trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains/<train_id>",
    view_func=ViewFuncWarpper(
        delete_train_view,
        description="删除单个训练",
        responses={
            "200": {"schema": TrainSchema, "description": "删除成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["trains_dev"],
        audit_log=True,
        # check_perm={"router_name": "", "access_code": ""}
    ),
    methods=["DELETE"],
)


trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains/<train_id>/<pod_name>/<container_name>/logs",
    view_func=ViewFuncWarpper(
        get_train_container_log,
        description="获取训练container日志",
        header=None,
        query=MonitorSchema,
        responses={
            "200": {"schema": dict, "description": "训练监控信息"},
            "404": {"schema": APIException, "description": "找不到对应的训练监控信息"},
        },
        tags=["train_dev"],
    ),
    methods=["GET"],
)


trains_dev_management.add_url_rule(
    rule="/v1/spaces/<space_id>/trains/<train_id>/containers",
    view_func=ViewFuncWarpper(
        get_train_pods_list_view,
        description="获取训练下容器列表",
        responses={
            "200": {"schema": dict, "description": "获取训练容器列表"},
            "404": {"schema": APIException, "description": "找不到对应的训练容器列表"},
        },
        tags=["train_dev"],
    ),
    methods=["GET"],
)
