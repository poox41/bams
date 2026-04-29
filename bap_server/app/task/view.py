#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/8 17:29
"""
from flask import request

from app.task.service import list_task, operate_task, get_resource_task, get_jump_info


def list_task_view(space_id):
    """
    function: 列出任务
    """
    task_type = request.args.get("task_type")
    username = request.args.get("username")
    begin_time = request.args.get("begin_time")
    end_time = request.args.get("end_time")
    task_status = request.args.get("task_status")
    return list_task(space_id, task_type, username, begin_time, end_time, task_status, True)


def operate_task_view(space_id, task_id):
    """
    function: 操作任务
    """
    task_data = request.get_json()
    operate_task(
        space_id=space_id, task_id=task_id, task_type=task_data["task_type"], task_status=task_data["task_status"]
    )
    return {}, 200


def get_resource_task_view(space_id):
    """
    function: 获取资源任务统计数据
    """
    return get_resource_task(space_id)


def get_jump_info_view(space_id):
    """
    function: 获取资源任务跳转信息
    """
    task_type = request.args.get("task_type")
    task_id = request.args.get("task_id")

    return get_jump_info(space_id, task_type, task_id)
