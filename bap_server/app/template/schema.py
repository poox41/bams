# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: schema.py
@Software: PyCharm
@Time    : 2022/2/11 1:37 下午
"""
from marshmallow import Schema, fields, validate
from app.ai_frameworks.schema import AiFrameWorkSchema
from app.template.models import TemplateTypeEnum


class TemplateSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    # path = fields.String()
    description = fields.String()
    status = fields.Bool()
    framework_id = fields.String()


class TemplatesSchema(Schema):
    id = fields.String()
    name = fields.String()
    framework_id = fields.String()
    framework = fields.Nested(AiFrameWorkSchema)
    description = fields.String()
    status = fields.Bool()
    created_at = fields.String()
    content = fields.String()
    type = fields.String()
    source = fields.String()
    is_public = fields.String()
    version = fields.String()
    user_id = fields.String()
    username = fields.String()
    file_id = fields.String()
    file_info = fields.Dict()


class TemplateCreateSchema(Schema):
    name = fields.String(required=True)
    type = fields.String(required=True, validate=validate.OneOf(list(TemplateTypeEnum._values.values())))
    framework_id = fields.String()
    file_id = fields.String(required=True)
    version = fields.String(required=True)
    description = fields.String()
    status = fields.Bool(required=True)


class TemplateSaveSchema(Schema):
    name = fields.String()
    file_id = fields.String()
    version = fields.String()
    description = fields.String()
    status = fields.Bool()


class TemplateManageSchema(Schema):
    action = fields.String(required=True, validate=validate.OneOf(['status',]))
    value = fields.String(required=True, validate=validate.OneOf(['1', "0"]))