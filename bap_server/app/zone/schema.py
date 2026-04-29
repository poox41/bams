#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/9/7 下午3:51
"""
from marshmallow import Schema, fields


class AreaSchema(Schema):
    id = fields.String(required=False)
    name = fields.String(required=True)


class EnvSchema(Schema):
    id = fields.String(required=False)
    name = fields.String(required=True)


class ZoneSchema(Schema):
    id = fields.String(required=False)
    name = fields.String(required=True)
    area = fields.Nested(AreaSchema, required=True)
    env = fields.Nested(EnvSchema, required=True)
    available = fields.Boolean(required=True)
    is_prod = fields.Boolean(required=False)
