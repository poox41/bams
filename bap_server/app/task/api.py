#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/8 17:28
"""
from flask import Blueprint

from app.scheduler.schema import TaskQuerySchema, TaskDataSchema
from app.task.schema import TaskPageDataSchema, TaskJumpSchema
from app.task.view import list_task_view, operate_task_view, get_resource_task_view, get_jump_info_view
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

task_management = Blueprint("task_management", __name__)

task_management.add_url_rule(
    rule="/v1/spaces/<space_id>/task",
    endpoint="list_task",
    view_func=ViewFuncWarpper(
        list_task_view,
        description="资源任务列表",
        query=TaskQuerySchema,
        query_opts={"only": ("task_type", "username", "begin_time", "end_time")},
        responses={
            "200": {
                "schema": paginate_schema(TaskPageDataSchema),
                "opts": {"exclude": "task_config", "many": True, },
                "description": "资源任务列表",
            },
            "404": {"schema": APIException, "description": "查询列表失败"},
        },
        tags=["task"],
        check_perm={"router_name": "ResourceTaskManagement", "access_code": "resourcesTask.query"},
    ),
    methods=["GET"],
)

task_management.add_url_rule(
    rule="/v1/spaces/<space_id>/task/<task_id>",
    endpoint="update_task",
    view_func=ViewFuncWarpper(
        operate_task_view,
        description="取消&终止任务",
        body=TaskDataSchema,
        body_opts={"only": ("task_type", "task_status")},
        responses={
            "200": {"schema": TaskDataSchema, "description": "操作任务"},
            "404": {"schema": APIException, "description": "操作任务失败"},
        },
        tags=["task"],
        check_perm={"router_name": "ResourceTaskManagement", "access_code": "resourcesTask.manage"},
        audit_log=True
    ),
    methods=["PUT"],
)

task_management.add_url_rule(
    rule="/v1/spaces/<space_id>/resources_task",
    endpoint="get_resource_task",
    view_func=ViewFuncWarpper(
        get_resource_task_view,
        description="资源任务统计",
        responses={
            "200": {"description": "资源任务统计"},
            "404": {"schema": APIException, "description": "资源任务统计失败"},
        },
        tags=["task"],
        check_perm={"router_name": "ResourceTaskManagement", "access_code": "resourcesTask.query"},
    ),
    methods=["GET"],
)

task_management.add_url_rule(
    rule="/v1/spaces/<space_id>/jump_info",
    endpoint="get_jump_info",
    view_func=ViewFuncWarpper(
        get_jump_info_view,
        query=TaskJumpSchema,
        description="获取任务页面跳转信息",
        responses={
            "200": {"description": "获取任务页面跳转信息"},
            "404": {"schema": APIException, "description": "信息获取失败"},
        },
        tags=["task"],
        check_perm={"router_name": "ResourceTaskManagement", "access_code": "resourcesTask.query"},
    ),
    methods=["GET"],
)
