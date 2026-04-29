# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/25 下午5:30
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import logging
from flask import request

from app.scheduler.schema import TaskCallbackSchema
from app.scheduler.callback_fun_register import task_callback_funcs
from app.scheduler.utils import update_task_status, get_task

LOG = logging.getLogger(__name__)


def task_callback_view():
    """
    function: 调度任务统一回调处理
    """
    # 暂无验证环节

    # 接收调度服务的回调参数
    task_info_schema = TaskCallbackSchema().load(request.get_json())
    if task_info_schema.errors:
        LOG.error(
            "task:{} callback failed Because: {}".format(task_info_schema.data.get("taskId"), task_info_schema.errors)
        )
        return
    task_data = task_info_schema.data

    # 首先更新统计表中的任务状态
    update_task_status(task_data["taskId"], task_data["newStatus"])
    task = get_task(task_data["taskId"])
    if not task:
        return {"msg": f"task {task_data['taskId']} not found"}, 500
    # 根据任务类型和任务状态, 分发到各个创建任务的服务/分别处理
    task_callback_fun = task_callback_funcs.get(task.task_type)
    if task_callback_fun and task_callback_fun.get(task_data["newStatus"]):
        task_callback_fun.get(task_data["newStatus"])(
            task_data["taskId"], task_data["newStatus"]
        )
    else:
        # 未注册的任务类型/某任务类型下的某个状态
        LOG.info("unregister task_type or task_status callback")

    return {}, 200
