#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/2/8 13:38
"""
from marshmallow import Schema, fields


class QuotaSpecSchema(Schema):
    id = fields.Integer(required=True)
    name = fields.String(required=True)
    cpu = fields.Float(required=True)
    memory = fields.Float(required=True)
    gpu = fields.Float(required=True)
    desc = fields.String(required=True)
