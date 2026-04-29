#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@CreateTime: 2022/4/19 下午3:56
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from marshmallow import Schema, fields


class OrganizationQuotaGroupSchema(Schema):
    space_id = fields.String(required=False)
    quota_group_id = fields.String(required=True)


class OrganizationSchema(Schema):
    id = fields.String(required=True)
    created_at = fields.String()
    short_name = fields.String(required=False)
    name = fields.String(required=True)
    description = fields.String()
    space_counts = fields.String()


class OrganizationSpaceSchema(Schema):
    id = fields.String(required=True)
    short_name = fields.String(required=False)
    name = fields.String(required=True)
    description = fields.String()
    spaces = fields.Dict()


class OrganizationWithRoleSchema(OrganizationSchema):
    organization_role = fields.String(required=True)


class OrganizationUserSchema(Schema):
    id = fields.String(required=True)
    phone_number = fields.String(required=True)
    email = fields.String(required=True)
    username = fields.String(required=True)
    created_at = fields.Float(required=False)
    updated_at = fields.Float(required=False)
