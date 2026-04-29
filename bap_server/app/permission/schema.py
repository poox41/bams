#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 22/1/18 下午12:15
"""
from marshmallow import Schema, fields


class PermissionSchema(Schema):
    id = fields.String(required=True)
    name = fields.String(required=True)
    route_name = fields.String(required=True)
    parent_id = fields.String(required=True)


class ButtonSchema(PermissionSchema):
    access_code = fields.String(required=True)


class MenuSchema(PermissionSchema):
    icon_class = fields.String(required=True)
    button = fields.Nested(ButtonSchema, required=True, many=True)


class DirectorySchema(PermissionSchema):
    icon_class = fields.String(required=True)
    menu = fields.Nested(MenuSchema, required=True, many=True)
