# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:35
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from flask import Blueprint
from app.utils.validator import ViewFuncWarpper
from app.category.schema import CategorySchema, CategoryQuerySchema
from app.category.view import list_category_tree_view

category_management = Blueprint("category_management", __name__)

category_management.add_url_rule(
    rule="/v1/category",
    endpoint="category_tree",
    view_func=ViewFuncWarpper(
        list_category_tree_view,
        query=CategoryQuerySchema,
        description=u"获取分类树",
        responses={
            "200": {
                "schema": CategorySchema,
                "opts": {"many": True}
            }
        },
        tags=["category"],
    ),
    methods=["GET"]
)
