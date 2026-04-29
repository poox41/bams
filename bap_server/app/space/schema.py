#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/9/7 下午3:51
"""
from marshmallow import Schema, fields


class SpaceSchema(Schema):
    from app.organization.schema import OrganizationSchema

    id = fields.String(required=True)
    name = fields.String(required=True)
    cpu = fields.Float(required=True)
    memory = fields.Float(required=True)
    gpu = fields.Float(required=True)

    organization_id = fields.String()
    organization = fields.Nested(OrganizationSchema, required=False)

    description = fields.String()
    created_at = fields.Float(required=True)

    short_name = fields.String(required=True)

    task_count = fields.Integer(required=True)


class SpaceWithUserRoleSchema(SpaceSchema):
    space_role = fields.String(required=True)


class SpaceListSchema(SpaceSchema):
    from app.user.schema import UserSchema

    admins = fields.Nested(UserSchema, many=True, required=True)
    user_count = fields.Integer(required=True)


class SpaceListAllUserSchema(SpaceSchema):
    from app.user.schema import UserSchema

    users = fields.Nested(UserSchema, many=True, required=True)


class SpacePageListSchema(SpaceSchema):
    user_count = fields.Integer(required=True)
