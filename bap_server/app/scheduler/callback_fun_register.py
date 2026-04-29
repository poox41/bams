# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/27 下午4:35
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

# 该装饰器用来统一配置注册各个发起调度任务的服务提供的回调函数
# 回调函数要求, 需要有两个参数用来接收: task_id   task_status
# 参数形式为位置参数, 顺序为: id  status

import functools
import logging

LOG = logging.getLogger(__name__)

task_callback_funcs = {}

task_type_list = ["train", "service", "compress", "workbench", "imgEnhancement", "videoFrame", "image"]
task_status_list = ["RUNNING", "SUCCESS", "PENDING", "FAILED", "CREATING"]


def register_callback(task_type, task_status):
    """
    注册任务状态回调函数
    :task
    """

    def wrapper(func):
        # 检查注册信息
        global task_callback_funcs, task_type_list, task_status_list
        if task_type not in task_type_list:
            raise RuntimeError("not found register task type {}".format(task_type))
        if task_status not in task_status_list:
            raise RuntimeError("not found register task status")

        if task_callback_funcs.get(task_type, {}).get(task_status):
            LOG.warning("callback func has been registed {} {}".format(task_type, task_status))
        task_callback_funcs.setdefault(task_type, {})[task_status] = func

        @functools.wraps(func)
        def wrap(*args, **kwargs):
            res = func(*args, **kwargs)
            return res

        return wrap

    return wrapper


if __name__ == "__main__":

    @register_callback("train", "RUNNING")
    def train_example(tid, status):
        """
        示例函数
        :param tid: 任务ID
        :param status: 回调任务状态
        """
        print("i am train callback func")
        print(f"task_id:{tid}")
        print(f"task_status:{status}")

    @register_callback("service", "SUCCESS")
    def train_example1(tid, status):
        """
        示例函数
        :param tid: 任务ID
        :param status: 回调任务状态
        """
        print("i am train callback func")
        print(f"task_id:{tid}")
        print(f"task_status:{status}")

    print(task_callback_funcs)
