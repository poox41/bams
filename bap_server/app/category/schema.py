# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:35
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from marshmallow import Schema, fields, validate

from app.algorithm_visualize.models import ComponentTypeEnum


class CategorySchema(Schema):
    """
    category模型
    """
    id = fields.String(required=False)
    name = fields.String(required=False)
    code = fields.String(required=True)
    children = fields.Dict()


class CategoryQuerySchema(Schema):
    code = fields.String(required=True)
    type = fields.String(validate=validate.OneOf(list(ComponentTypeEnum._values.values())))
