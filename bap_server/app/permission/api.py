#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 22/1/18 下午12:15
"""
from flask import Blueprint

from app.permission.schema import DirectorySchema
from app.permission.view import init_permission_view, permission_list_view
from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper

permission_management = Blueprint("permission_management", __name__)


permission_management.add_url_rule(
    rule='/v1/permissions',
    endpoint='permission_list',
    view_func=ViewFuncWarpper(
        permission_list_view,
        description="获取权限树",
        responses={
            "200": {"schema": DirectorySchema, "description": u"权限信息"},
            "404": {"schema": APIException, "description": u"找不到权限信息"}
        },
        tags=["permission"]
    ),
    methods=["GET"]
)


