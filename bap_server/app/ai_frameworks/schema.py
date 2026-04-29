# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: schema.py
@Software: PyCharm
@Time    : 2022/2/11 10:36 上午
"""
from marshmallow import Schema, fields


class AiFrameWorkSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    description = fields.String()
    frame_type = fields.String()
