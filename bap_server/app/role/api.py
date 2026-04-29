#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/1/18 14:52
"""
from flask import Blueprint

from app.role.schema import RoleSchema, RoleQuerySchema
from app.role.view import create_role_view, list_role_view, delete_role_view, update_role_view, role_detail_view, \
    list_all_role_view
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

role_management = Blueprint("role_management", __name__)


role_management.add_url_rule(
    rule="/v1/role",
    endpoint="create_role",
    view_func=ViewFuncWarpper(
        create_role_view,
        description=u"新增角色",
        body=RoleSchema,
        body_opts={
            "only": ("role_name", "is_available", "permission_ids"),
            "partial": ("role_name", "is_available", "permission_ids"),
        },
        responses={
            "200": {"schema": RoleSchema, "description": u"新增角色"},
            "404": {"schema": APIException, "description": u"新增角色失败"},
        },
        tags=["role"],
    ),
    methods=["POST"],
)


role_management.add_url_rule(
    rule="/v1/role/<role_id>",
    endpoint="update_role",
    view_func=ViewFuncWarpper(
        update_role_view,
        description=u"修改角色",
        body=RoleSchema,
        body_opts={
            "only": ("role_name", "is_available", "permission_ids"),
            "partial": ("role_name", "is_available", "permission_ids"),
        },
        responses={
            "200": {"schema": RoleSchema, "description": u"修改角色"},
            "404": {"schema": APIException, "description": u"修改角色失败"},
        },
        tags=["role"],
    ),
    methods=["PUT"],
)


role_management.add_url_rule(
    rule="/v1/role/<role_id>",
    endpoint="delete_role",
    view_func=ViewFuncWarpper(
        delete_role_view,
        description=u"根据id删除角色",
        responses={
            "200": {"description": u"根据id删除角色成功"},
            "404": {"schema": APIException, "description": u"根据id删除角色失败"},
        },
        tags=["role"],
    ),
    methods=["DELETE"],
)


role_management.add_url_rule(
    rule="/v1/role",
    endpoint="list_role",
    view_func=ViewFuncWarpper(
        list_role_view,
        description=u"获取角色列表",
        query=RoleQuerySchema,
        responses={
            "200": {
                "schema": paginate_schema(RoleSchema),
                "opts": {"many": True, "exclude": ("permission_ids", "role_code")},
                "description": u"获取角色列表",
            },
            "404": {"schema": APIException, "description": u"获取角色列表失败"},
        },
        tags=["role"],
    ),
    methods=["GET"],
)


role_management.add_url_rule(
    rule="/v1/role/<role_id>",
    endpoint="role_detail",
    view_func=ViewFuncWarpper(
        role_detail_view,
        description=u"根据id获取角色",
        responses={
            "200": {"schema": RoleSchema, "description": u"根据id获取角色"},
            "404": {"schema": APIException, "description": u"根据id获取角色失败"},
        },
        tags=["role"],
    ),
    methods=["GET"],
)

role_management.add_url_rule(
    rule="/v1/role/all",
    endpoint="list_all_role",
    view_func=ViewFuncWarpper(
        list_all_role_view,
        description=u"获取所有的角色列表",
        responses={
            "200": {
                "schema": RoleSchema,
                "opts": {"many": True, "exclude": ("permission_ids", "role_code")},
                "description": u"获取所有角色列表",
            },
            "404": {"schema": APIException, "description": u"获取所有角色列表"},
        },
        tags=["role"],
    ),
    methods=["GET"],
)
