#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/5/15 上午10:49
"""

from marshmallow import Schema, fields


class SettingSchema(Schema):
    id = fields.String()
    config_type = fields.String()
    config_key = fields.String()
    config_value = fields.String()
    used_value = fields.String()
    desc = fields.String()


class SSOSettingSchema(Schema):
    enable_local_login = fields.Boolean(required=True)


class SettingsSchema(Schema):
    settings = fields.Dict()
