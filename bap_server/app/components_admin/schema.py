# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/3/28 下午13:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from marshmallow import Schema, fields, validate

from app.ai_frameworks.schema import AiFrameWorkSchema
from app.algorithm_visualize.models import ComponentTypeEnum


class ComponentsAdminSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    type = fields.String(required=True, validate=validate.OneOf(list(ComponentTypeEnum._values.values())))
    version = fields.String(required=True)
    status = fields.String()
    file_id = fields.String(required=True)
    file_info = fields.Dict()
    no = fields.String()
    framework_id = fields.String()
    framework = fields.Nested(AiFrameWorkSchema)
    created_at = fields.String()
    description = fields.String()
    is_only_one = fields.Boolean(required=True)
    run_params = fields.List(fields.Dict(), required=True)
    input_params = fields.List(fields.Dict(), required=True)
    output_params = fields.List(fields.Dict(), required=True)
    first_category_id = fields.String(required=True)
    second_category_id = fields.String(required=True)


class ComponentsAdminSaveSchema(Schema):
    name = fields.String()
    version = fields.String()
    file_id = fields.String()
    no = fields.String()
    description = fields.String()
    is_only_one = fields.Boolean()
    status = fields.String()
    run_params = fields.List(fields.Dict())
    input_params = fields.List(fields.Dict())
    output_params = fields.List(fields.Dict())
    first_category_id = fields.String()
    second_category_id = fields.String()


class ComponentsAdminListSchema(Schema):
    id = fields.String()
    name = fields.String()
    type = fields.String()
    version = fields.String()
    status = fields.String()
    framework = fields.Nested(AiFrameWorkSchema)
    description = fields.String()
    created_at = fields.String()
    first_category_id = fields.String()
    second_category_id = fields.String()


class ComponentsManageSchema(Schema):
    action = fields.String(required=True, validate=validate.OneOf(['enable', "only"]))
    value = fields.String(required=True, validate=validate.OneOf(['1', "0"]))