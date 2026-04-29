#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/1/18 15:18
"""
from marshmallow import Schema, fields

from app.permission.schema import DirectorySchema


class RoleSchema(Schema):
    id = fields.Integer()
    role_name = fields.String(required=True)
    is_available = fields.Boolean(required=True)
    permission_ids = fields.List(fields.String(), required=True)
    mode = fields.String(required=False)


class RoleQuerySchema(Schema):
    role_name = fields.String()
    order_type = fields.String()


class RolePermissionSchema(Schema):
    role_name = fields.String(required=True)
    permissions = fields.Nested(DirectorySchema, many=True, required=True)


class RolePermissionQuerySchema(Schema):
    space_id = fields.String()


class RolePermissionsSchema(Schema):
    role_status = fields.String(required=True)
    permissions = fields.Nested(DirectorySchema, many=True, required=True)
