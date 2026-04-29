# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: view.py
@Software: PyCharm
@Time    : 2022/2/11 1:36 下午
"""
from flask import request
from flask_babel import lazy_gettext as gettext

from app.utils.api_exception import BadRequestException, NotFoundException
from app.auth.auth import require_login, get_current_user
from app.template.schema import TemplateSchema, TemplateCreateSchema, TemplatesSchema, TemplateSaveSchema, TemplateManageSchema
from app.template.service import (
    list_template_service,
    list_templates_admin,
    create_template_admin,
    get_template_admin,
    save_template_admin,
    manage_template_admin,
    delete_template_admin
)


def list_template_view(space_id):
    """列出代码模板"""
    framework_id = request.args.get("framework_id")
    type = request.args.get("type")
    templates = list_template_service(framework_id, type)
    if not templates:
        return []
    return TemplateSchema(many=True).dump(templates).data, 200


def list_templates_admin_view(space_id):
    """
    模板后台管理-列表
    """
    require_login()

    name = request.args.get("name")

    return list_templates_admin(space_id, name=name)


def create_template_admin_view(space_id):
    """
    模板后台管理-创建
    """
    require_login()

    template_data, err = TemplateCreateSchema().load(request.get_json())

    if err:
        raise BadRequestException(err)
    user = get_current_user()
    template_data['user_id'] = user.id
    template_data['user_name'] = user.name
    return create_template_admin(space_id, template_data)


def get_template_admin_view(space_id, template_id):
    """
    模板后台管理-详情
    """
    require_login()

    component = get_template_admin(space_id, template_id)
    if not component:
        raise NotFoundException(gettext("template with id {} does not exists").format(component))

    return TemplatesSchema().dump(component).data, 200


def save_template_admin_view(space_id, template_id):
    """
    模板后台管理-编辑
    """
    require_login()

    template_data, err = TemplateSaveSchema().load(request.get_json())

    if err:
        raise BadRequestException(err)

    return save_template_admin(space_id, template_id, template_data)


def manage_template_admin_view(space_id, template_id):
    """
    模板后台管理-管理  模板上下线
    """
    require_login()

    manage_params, err = TemplateManageSchema().load(request.get_json())

    if err:
        raise BadRequestException(err)

    return manage_template_admin(space_id, template_id, manage_params)


def delete_template_admin_view(space_id, template_id):
    """
    模板后台管理-删除
    """
    require_login()

    return delete_template_admin(space_id, template_id)

