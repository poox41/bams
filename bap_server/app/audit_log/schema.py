#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/2 16:24
"""
from marshmallow import Schema, fields, validate


class AuditLogSchema(Schema):
    id = fields.Integer(required=True)
    detail = fields.String(required=True)
    request_path = fields.String(required=True)
    request_params = fields.Dict(required=True)
    request_method = fields.String(required=True)
    request_ip = fields.String(required=True)
    space_id = fields.String(required=True)
    user_id = fields.String(required=True)
    username = fields.String(required=True)
    created_at = fields.Float(required=True)
    request_result=fields.String()
    begin_time = fields.Float()
    end_time = fields.Float()
    order_type = fields.String(validate=validate.OneOf(["asc", "desc"]), default="desc")
