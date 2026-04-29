# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from marshmallow import Schema, fields
from app.algorithm_development.schema import ListAlgorithmDevelopSchema
from app.trains_dev.schema import ContainerResourceSchema


class ListComponentSchema(Schema):
    id = fields.String()
    name = fields.String()


class ComponentSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    source = fields.String(required=True)
    type = fields.String(required=True)
    status = fields.String()
    no = fields.String()
    icon_class = fields.String()
    description = fields.String()
    is_only_one = fields.Boolean(required=True)
    run_params = fields.List(fields.Dict(), required=True)
    input_params = fields.List(fields.Dict(), required=True)
    output_params = fields.List(fields.Dict(), required=True)
    first_category_id = fields.String(required=True)
    second_category_id = fields.String(required=False)


class CanvasSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    description = fields.String()
    run_status = fields.String()
    configure = fields.Nested(ContainerResourceSchema)
    to_train = fields.Boolean()
    canvas_data = fields.List(fields.Dict(), required=True)
    algorithm = fields.Nested(ListAlgorithmDevelopSchema)
