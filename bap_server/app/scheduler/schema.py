# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/25 下午2:05
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from marshmallow import Schema, fields, validate

from app.scheduler.models import TaskTypeEnum, TaskStatusEnum


class TaskDataSchema(Schema):
    task_id = fields.String(required=True)
    task_name = fields.String(required=True)
    task_type = fields.String(required=True, validate=validate.OneOf(list(TaskTypeEnum._values.values())))
    task_config = fields.Dict(required=True)
    space_id = fields.String(required=True)
    user_id = fields.String(required=True)
    task_status = fields.String()
    created_at = fields.Float()


class TaskCallbackSchema(Schema):
    taskId = fields.String(required=True)
    oldStatus = fields.String(required=True)
    newStatus = fields.String(required=True)


class TaskQuerySchema(Schema):
    task_id = fields.String(required=True)
    task_type = fields.String(required=True, validate=validate.OneOf(list(TaskTypeEnum._values.values())))
    task_status = fields.String(required=False)
    operate_type = fields.String(required=True, validate=validate.OneOf([""]))
    user_id = fields.String(required=True)
    begin_time = fields.Float(required=True)
    end_time = fields.Float(required=True)
