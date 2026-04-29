# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/3/28 下午13:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from flask import g, request
from app.auth.auth import require_platform_admin
from flask_babel import lazy_gettext as gettext
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.components_admin.service import (
    list_components_admin,
    create_component_admin,
    get_component_admin,
    save_component_admin,
    check_component_admin,
    manage_component_admin,
    delete_component_admin
)
from app.components_admin.schema import ComponentsAdminSchema, ComponentsManageSchema, ComponentsAdminSaveSchema


def list_components_admin_view(space_id):
    """
    组件后台管理-列表
    """
    require_platform_admin()

    name = request.args.get("name")
    first_cat = request.args.get("first_cat")
    second_cat = request.args.get("second_cat")

    return list_components_admin(space_id, name=name, first_cat=first_cat, second_cat=second_cat)


def create_component_admin_view(space_id):
    """
    组件后台管理-创建
    """
    require_platform_admin()

    component_data, err = ComponentsAdminSchema().load(request.get_json())

    if err:
        raise BadRequestException(err)
    return create_component_admin(space_id, component_data)


def get_component_admin_view(space_id, component_id):
    """
    组件后台管理-详情
    """
    require_platform_admin()

    component = get_component_admin(space_id, component_id)
    if not component:
        raise NotFoundException(gettext("component with id {} does not exists").format(component))

    return ComponentsAdminSchema().dump(component).data, 200


def save_component_admin_view(space_id, component_id):
    """
    组件后台管理-编辑
    """
    require_platform_admin()

    component_data, err = ComponentsAdminSaveSchema().load(request.get_json())

    if err:
        raise BadRequestException(err)

    return save_component_admin(space_id, component_id, component_data)


def delete_component_admin_view(space_id, component_id):
    require_platform_admin()

    return delete_component_admin(space_id, component_id)


def check_component_admin_view(space_id, file_id):
    """
    组件后台管理-校验
    """
    require_platform_admin()

    return check_component_admin(space_id, file_id)


def manage_component_admin_view(space_id, component_id):
    """
    组件管理后台-管理  组件上下线/组件在画布中唯一性设置
    """
    require_platform_admin()

    manage_params, err = ComponentsManageSchema().load(request.get_json())

    if err:
        raise BadRequestException(err)

    return manage_component_admin(space_id, component_id, manage_params)
