#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/1/18 15:18
"""
from flask import request

from app.role.schema import RoleSchema
from app.role.service import (
    create_role,
    list_role,
    delete_role,
    update_role,
    role_detail,
    role_permissions,
    update_space_user_role,
    list_all_role,
)


def create_role_view():
    """创建角色"""
    role_schema = (
        RoleSchema(only=("role_name", "is_available", "permission_ids", "mode")).load(request.get_json()).data
    )
    return create_role(role_schema)


def update_role_view(role_id):
    """修改角色"""
    role_schema = (
        RoleSchema(only=("role_name", "is_available", "permission_ids", "mode")).load(request.get_json()).data
    )
    return update_role(role_schema, role_id)


def delete_role_view(role_id):
    """删除角色"""
    return delete_role(role_id)


def list_role_view():
    """角色列表"""
    return list_role(True)


def role_detail_view(role_id):
    """角色详情"""
    return role_detail(role_id)


def role_permissions_view():
    """当前租户下角色权限"""
    space_id = request.args.get("space_id")
    return role_permissions(space_id)


def update_space_user_role_view(space_id, user_id):
    """修改租户下用户的角色"""
    role_schema = RoleSchema(only=("id",)).load(request.get_json()).data
    return update_space_user_role(role_schema["id"], space_id, user_id)


def list_all_role_view():
    """获取系统所有角色列表"""
    return list_all_role()
