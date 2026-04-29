# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: schema.py
@Software: PyCharm
@Time    : 2021/12/28 11:03 上午
"""
from marshmallow import Schema, fields


class TagGroupSchema(Schema):
    id = fields.String()
    description = fields.String()
    space_id = fields.String(required=True)
    user_id = fields.String(required=True)
    user_name = fields.String(required=True)
    label_group_name = fields.String(required=True)
    label_count = fields.Integer(required=True)
    created_at = fields.String()


class TagLabelSchema(Schema):
    id = fields.String()
    tag_group_id = fields.String(required=True)
    label_name = fields.String(required=True)
    space_id = fields.String(required=True)
