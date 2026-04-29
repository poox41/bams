# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/3/28 下午13:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from flask import Blueprint
from app.utils.validator import ViewFuncWarpper
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema

from app.components_admin.schema import ComponentsAdminSchema, ComponentsAdminListSchema, ComponentsManageSchema, ComponentsAdminSaveSchema
from app.components_admin.view import (
    list_components_admin_view,
    create_component_admin_view,
    get_component_admin_view,
    save_component_admin_view,
    check_component_admin_view,
    delete_component_admin_view,
    manage_component_admin_view,
)

components_admin_management = Blueprint("components_admin_management", __name__)

components_admin_management.add_url_rule(
    rule="/v1/spaces/<space_id>/components_admin",
    endpoint="list_components_admin",
    view_func=ViewFuncWarpper(
        list_components_admin_view,
        description="组件管理后台-列表",
        responses={
            "200": {"schema": paginate_schema(ComponentsAdminListSchema), "opts": {"many": True}}
        },
        tags=["components_admin"],
    ),
    methods=["GET"],
)

components_admin_management.add_url_rule(
    rule="/v1/spaces/<space_id>/components_admin",
    endpoint="create_components_admin",
    view_func=ViewFuncWarpper(
        create_component_admin_view,
        description="组件管理后台-创建",
        body=ComponentsAdminSchema,
        responses={
            "201": {"schema": ComponentsAdminSchema, "description": "添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["components_admin"],
    ),
    methods=["POST"],
)

components_admin_management.add_url_rule(
    rule="/v1/spaces/<space_id>/components_admin/<component_id>",
    endpoint="get_components_admin",
    view_func=ViewFuncWarpper(
        get_component_admin_view,
        description="组件管理后台-详情",
        responses={
            "200": {"schema": ComponentsAdminSchema, "opts": {"exclude": ("path", "file_id")}, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["components_admin"],
    ),
    methods=["GET"],
)

components_admin_management.add_url_rule(
    rule="/v1/spaces/<space_id>/components_admin/<component_id>",
    endpoint="save_components_admin",
    view_func=ViewFuncWarpper(
        save_component_admin_view,
        description="组件管理后台-编辑",
        responses={
            "201": {
                "schema": ComponentsAdminSaveSchema,
                "opts": {
                    "only": (
                        "name",
                        "version",
                        "file_id",
                        "description",
                        "is_only_one",
                        "status",
                        "first_category_id",
                        "second_category_id",
                        "run_params",
                        "input_params",
                        "output_params",
                    )
                },
                "description": "保存成功",
            },
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["components_admin"],
    ),
    methods=["PATCH"],
)

components_admin_management.add_url_rule(
    rule="/v1/spaces/<space_id>/components_admin/<component_id>",
    endpoint="delete_components_admin",
    view_func=ViewFuncWarpper(
        delete_component_admin_view,
        description="组件管理后台-删除",
        responses={
            "200": {"schema": ComponentsAdminSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["components_admin"],
    ),
    methods=["DELETE"],
)

components_admin_management.add_url_rule(
    rule="/v1/spaces/<space_id>/components_admin/check/<file_id>",
    endpoint="check_components_admin",
    view_func=ViewFuncWarpper(
        check_component_admin_view,
        description="组件管理后台-校验",
        responses={
            "201": {"schema": ComponentsAdminSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["components_admin"],
    ),
    methods=["GET"],
)

components_admin_management.add_url_rule(
    rule="/v1/spaces/<space_id>/components_admin/<component_id>/manage",
    endpoint="manage_components_admin",
    view_func=ViewFuncWarpper(
        manage_component_admin_view,
        description="组件管理后台-管理",
        body=ComponentsManageSchema,
        responses={
            "201": {"schema": ComponentsAdminSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["components_admin"],
    ),
    methods=["PATCH"],
)
