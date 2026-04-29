#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/5/15 上午10:49
"""

from marshmallow import Schema, fields


class SSOIdentityProviderSchema(Schema):
    id = fields.String(required=False)
    name = fields.String(required=True)
    description = fields.String(required=False)
    login_url = fields.String(required=True)
    secret_key = fields.String(required=False)
