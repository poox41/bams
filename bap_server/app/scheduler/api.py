# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/25 下午5:26
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from flask import Blueprint
from app.scheduler.models import SCHEDULER_CALLBACK_URL

from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper
from app.scheduler.schema import TaskCallbackSchema
from app.scheduler.view import task_callback_view

scheduler_management = Blueprint("scheduler_management", __name__)


scheduler_management.add_url_rule(
    rule=SCHEDULER_CALLBACK_URL,
    endpoint="task_callback",
    view_func=ViewFuncWarpper(
        task_callback_view,
        description="调度服务统一回调接口",
        body=TaskCallbackSchema,
        header=None,
        responses={
            "200": {"schema": TaskCallbackSchema, "description": "任务回调"},
            "404": {"schema": APIException, "description": "任务回调失败"},
        },
        tags=["scheduler_callback"],
    ),
    methods=["POST"],
)


