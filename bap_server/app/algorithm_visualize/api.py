# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from flask import Blueprint

from app.utils.validator import ViewFuncWarpper
from app.utils.api_exception import APIException

from app.algorithm_visualize.schema import ListComponentSchema, ComponentSchema, CanvasSchema
from app.algorithm_visualize.view import (
    list_components_view,
    create_components_view,
    get_component_view,
    update_component_view,
    save_canvas_view,
    get_canvas_view,
    delete_canvas_view,
    cancel_canvas_view,
    stop_canvas_view,
    get_single_component_log,
    get_component_logs,
)

algorithm_visualize_management = Blueprint("algorithm_visualize_management", __name__)

algorithm_visualize_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm/<algorithm_id>/visualize/components",
    endpoint="list_components",
    view_func=ViewFuncWarpper(
        list_components_view,
        description="组件列表",
        responses={
            "200": {
                "schema": ComponentSchema,
                "opts": {"many": True},
                "description": "组件列表",
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["GET"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/algorithm/visualize/components",
    endpoint="create_components",
    view_func=ViewFuncWarpper(
        create_components_view,
        description="创建组件",
        body=ComponentSchema,
        responses={
            "201": {"schema": ComponentSchema, "description": "添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["algorithm_visualize"],
    ),
    methods=["POST"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/algorithm/visualize/components/<component_id>",
    endpoint="get_components",
    view_func=ViewFuncWarpper(
        get_component_view,
        description="获取组件详情",
        responses={
            "200": {"schema": ComponentSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["algorithm_visualize"],
    ),
    methods=["GET"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/algorithm/visualize/components/<component_id>",
    endpoint="update_components",
    view_func=ViewFuncWarpper(
        update_component_view,
        body=ComponentSchema,
        body_opts={"only": ("name", "description")},
        description="更新组件信息",
        responses={
            "200": {
                "200": {"schema": ComponentSchema, "description": "请求成功"},
                "400": {"schema": APIException, "description": "请求内容无效"},
                "409": {"schema": APIException, "description": "存在冲突"},
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["PATCH"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm/<algorithm_id>/visualize/canvas",
    endpoint="save_canvas",
    view_func=ViewFuncWarpper(
        save_canvas_view,
        body=CanvasSchema,
        body_opts={"only": ("name", "description", "canvas_data", "to_train")},
        description="保存画布",
        responses={
            "200": {
                "200": {"schema": CanvasSchema, "description": "请求成功"},
                "400": {"schema": APIException, "description": "请求内容无效"},
                "409": {"schema": APIException, "description": "存在冲突"},
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["POST"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm/<algorithm_id>/visualize/canvas",
    endpoint="get_canvas",
    view_func=ViewFuncWarpper(
        get_canvas_view,
        description="获取可视化项目最新画布",
        responses={
            "200": {
                "200": {"schema": CanvasSchema, "description": "请求成功"},
                "400": {"schema": APIException, "description": "请求内容无效"},
                "409": {"schema": APIException, "description": "存在冲突"},
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["GET"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm/<algorithm_id>/canvas/<canvas_id>/stop",
    endpoint="stop_canvas_training",
    view_func=ViewFuncWarpper(
        stop_canvas_view,
        description="终止训练",
        responses={
            "200": {
                "200": {"schema": CanvasSchema, "description": "请求成功"},
                "400": {"schema": APIException, "description": "请求内容无效"},
                "409": {"schema": APIException, "description": "存在冲突"},
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["DELETE"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm/<algorithm_id>/canvas/<canvas_id>/cancel",
    endpoint="cancel_canvas_training",
    view_func=ViewFuncWarpper(
        cancel_canvas_view,
        description="取消排队",
        responses={
            "200": {
                "200": {"schema": CanvasSchema, "description": "请求成功"},
                "400": {"schema": APIException, "description": "请求内容无效"},
                "409": {"schema": APIException, "description": "存在冲突"},
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["DELETE"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm/<algorithm_id>/canvas/<canvas_id>",
    endpoint="delete_canvas_training",
    view_func=ViewFuncWarpper(
        delete_canvas_view,
        description="退出训练模式",
        responses={
            "200": {
                "200": {"schema": CanvasSchema, "description": "请求成功"},
                "400": {"schema": APIException, "description": "请求内容无效"},
                "409": {"schema": APIException, "description": "存在冲突"},
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["DELETE"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm/<algorithm_id>/canvas/<canvas_id>/log/<component_id>",
    endpoint="get_single_component_log",
    view_func=ViewFuncWarpper(
        get_single_component_log,
        description="查看单个组件日志",
        responses={
            "200": {
                "200": {"schema": CanvasSchema, "description": "请求成功"},
                "400": {"schema": APIException, "description": "请求内容无效"},
                "409": {"schema": APIException, "description": "存在冲突"},
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["GET"],
)

algorithm_visualize_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm/<algorithm_id>/canvas/<canvas_id>/log",
    endpoint="get_component_logs",
    view_func=ViewFuncWarpper(
        get_component_logs,
        description="查看全部组件日志",
        responses={
            "200": {
                "200": {"schema": CanvasSchema, "description": "请求成功"},
                "400": {"schema": APIException, "description": "请求内容无效"},
                "409": {"schema": APIException, "description": "存在冲突"},
            }
        },
        tags=["algorithm_visualize"],
    ),
    methods=["GET"],
)
