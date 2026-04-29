# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:35
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from flask import g, request
from flask_babel import lazy_gettext as gettext
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.category.service import list_category_tree_with_type, get_category


def list_category_tree_view():
    """
    获取分类树
    """
    cat_root_id = request.args.get('code', '')
    component_type = request.args.get('type', '')
    if not cat_root_id:
        raise BadRequestException(gettext('code must be not null'))
    parent_cat = get_category(cat_root_id)
    if not parent_cat:
        raise NotFoundException('not exists')
    return list_category_tree_with_type(parent_cat.id, component_type)['children']
