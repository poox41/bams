# -*- coding: utf-8 -*-

"""
    代码模板
@Author  : yuanyu.jiang
@FileName: api.py
@Software: PyCharm
@Time    : 2022/2/11 1:36 下午
"""
from flask import Blueprint

from app.template.schema import TemplateSchema, TemplatesSchema, TemplateCreateSchema, TemplateSaveSchema, TemplateManageSchema
from app.template.view import (
    list_template_view,
    list_templates_admin_view,
    create_template_admin_view,
    get_template_admin_view,
    save_template_admin_view,
    manage_template_admin_view,
    delete_template_admin_view
)
from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper
from app.utils.common import paginate_schema
template_management = Blueprint("template_management", __name__)

template_management.add_url_rule(
    rule="/v1/spaces/<space_id>/template",
    view_func=ViewFuncWarpper(
        list_template_view,
        description=u"列出代码模板信息",
        responses={
            "200": {"schema": TemplateSchema, "description": u"代码模板信息"},
            "404": {"schema": APIException, "description": u"找不到对应的代码模板信息"},
        },
        tags=["template"],
    ),
    methods=["GET"],
)

template_management.add_url_rule(
    rule="/v1/spaces/<space_id>/templates",
    endpoint="list_templates_admin_view",
    view_func=ViewFuncWarpper(
        list_templates_admin_view,
        description="模板管理后台-列表",
        responses={
            "200": {"schema": paginate_schema(TemplatesSchema), "opts": {"only": (
                "id", "name", "status", "framework", "created_at", "description", "version"
            ), "many": True}}
        },
        tags=["templates_admin"],
    ),
    methods=["GET"],
)

template_management.add_url_rule(
    rule="/v1/spaces/<space_id>/templates",
    endpoint="create_template_admin_view",
    view_func=ViewFuncWarpper(
        create_template_admin_view,
        description="模板管理后台-创建",
        body=TemplateCreateSchema,
        responses={
            "201": {"schema": TemplatesSchema, "description": "添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["templates_admin"],
    ),
    methods=["POST"],
)

template_management.add_url_rule(
    rule="/v1/spaces/<space_id>/templates/<template_id>",
    endpoint="get_template_admin",
    view_func=ViewFuncWarpper(
        get_template_admin_view,
        description="模板管理后台-详情",
        responses={
            "200": {"schema": TemplatesSchema, "opts": {"exclude": ("file_id")}, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["templates_admin"],
    ),
    methods=["GET"],
)

template_management.add_url_rule(
    rule="/v1/spaces/<space_id>/templates/<template_id>",
    endpoint="save_template_admin",
    view_func=ViewFuncWarpper(
        save_template_admin_view,
        description="模板管理后台-编辑",
        body=TemplateSaveSchema,
        responses={
            "201": {
                "schema": TemplatesSchema,
                "opts": {
                    "only": (
                        "name",
                        "version",
                        "file_id",
                        "description",
                        "status",
                    )
                },
                "description": "保存成功",
            },
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["templates_admin"],
    ),
    methods=["PUT"],
)


template_management.add_url_rule(
    rule="/v1/spaces/<space_id>/templates/<template_id>",
    endpoint="delete_template_admin",
    view_func=ViewFuncWarpper(
        delete_template_admin_view,
        description="模板管理后台-删除",
        responses={
            "200": {"schema": TemplatesSchema, "opts": {"exclude": ("file_id")}, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["templates_admin"],
    ),
    methods=["DELETE"],
)

template_management.add_url_rule(
    rule="/v1/spaces/<space_id>/templates/<template_id>/manage",
    endpoint="manage_template_admin",
    view_func=ViewFuncWarpper(
        manage_template_admin_view,
        description="模板管理后台-管理",
        body=TemplateManageSchema,
        responses={
            "201": {"schema": TemplatesSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["templates_admin"],
    ),
    methods=["PATCH"],
)