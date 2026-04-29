#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/11 11:07
"""
from marshmallow import Schema, fields, validate

from app.user.schema import UserSchema
from app.scheduler.models import TaskTypeEnum, TaskStatusEnum


class ResourceTaskSchema(Schema):
    """资源任务统计"""

    cpu = fields.Decimal()
    gpu = fields.Decimal()
    memory = fields.Decimal()
    used_cpu = fields.Decimal()
    used_gpu = fields.Decimal()
    used_memory = fields.Decimal()
    task_count = fields.Integer()
    task_running_count = fields.Integer()
    task_success_count = fields.Integer()
    task_failed_count = fields.Integer()
    task_waiting_count = fields.Integer()


class TaskPageDataSchema(Schema):
    task_id = fields.String(required=True)
    task_name = fields.String(required=True)
    task_type = fields.String(required=True, validate=validate.OneOf(list(TaskTypeEnum._values.values())))
    task_msg = fields.String()
    space_id = fields.String(required=True)
    user_id = fields.String(required=True)
    task_status = fields.String(validate=validate.OneOf(list(TaskStatusEnum._values.values())))
    created_at = fields.Float()
    user = fields.Nested(UserSchema, many=False)
    resources_info = fields.Dict()


class TaskJumpSchema(Schema):
    task_id = fields.String(required=True)
    task_type = fields.String(required=True, validate=validate.OneOf(list(TaskTypeEnum._values.values())))

