#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/9/7 下午3:51
"""
from marshmallow import Schema, fields, validate

from app.permission.schema import DirectorySchema


class OpenApiTokenSchema(Schema):
    id = fields.String(required=True)
    name = fields.String(required=True)
    access_key = fields.String(required=True, attribute="id")
    secert_key = fields.String(required=False)


class ChangePwdSchema(Schema):
    old_password = fields.String(required=True)
    new_password = fields.String(required=True)


class UserSearchQuerySchema(Schema):
    username = fields.String()


class UserSpaceListFilterSchema(Schema):
    service = fields.String()


class UserCreateSchema(Schema):
    id = fields.String(required=False)
    email = fields.String(required=True)
    username = fields.String(required=True)
    password = fields.String(required=True)
    platform_role = fields.String(required=True)
    company_name = fields.String(required=True)
    phone_number = fields.String(required=True)
    is_frozen = fields.Boolean(required=False)
    locale = fields.String(required=False)
    timezone = fields.String(required=False)


class UserSchema(Schema):
    id = fields.String(required=True)

    phone_number = fields.String(required=True)
    email = fields.String(required=True)

    username = fields.String(required=True)
    company_name = fields.String(required=True)
    is_frozen = fields.Boolean(required=True)
    space_role = fields.String(required=True)
    space_role_id = fields.Integer(required=True)
    organization_role = fields.String(required=True)
    platform_role = fields.String(required=True)
    role_name = fields.String(required=True)
    locale = fields.String(required=False)
    timezone = fields.String(required=False)
    created_at = fields.Float(required=False)
    updated_at = fields.Float(required=False)

    enabled = fields.Boolean(required=True)

    permission = fields.Nested(DirectorySchema, many=True, required=True)
    role_id = fields.Integer(required=False)


class OAuth2UserSchema(UserSchema):
    oauth2_info_completed = fields.Boolean(required=True)
    agreement = fields.Boolean(required=False)
