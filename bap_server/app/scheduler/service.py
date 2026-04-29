# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/16 上午10:24
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import json

from app.config.common import config
from app.utils.restful_client import RestClient
from app.utils.api_exception import BadRequestException, APIException

# 创建资源
CREATE_DEPLOYMENT_URI = "/task/deployment/create"
CREATE_JOB_URI = "/task/job/create"

# 查询资源
GET_DEPLOYMENT_TASK_URI = "/task/deployment/{taskId}/status"
GET_JOB_TASK_URI = "/task/job/{taskId}/status"

# 终止运行状态的task
STOP_TASK_URI = "/task/{taskId}/stop"

# 重启停止状态的task
RESTART_TASK_URI = "/task/{taskId}/restart"

# 取消排队中的task
CANCEL_TASK_URI = "/task/{taskId}/cancel"

# 删除资源
DELETE_TASK_URI = "/task/{taskId}/delete"

# 删除指定namespace下的任务
DELETE_TASKS_OF_NAMESPACE_URI = "/task/namespace/{namespace}/delete"


class DapScheduleClient(RestClient):
    """
    Class: DAP调度服务客户端
    """

    def __init__(self, base_url=config.DAP_SCHEDULE_BASE_URL, headers={}):
        super(DapScheduleClient, self).__init__(base_url)

        self.headers = {"Content-Type": "application/json", "Accept": "*/*"}
        self.headers.update(headers)

    def get_task(self, tid, t_type="job"):
        """
        function: 从调度服务获取创建的资源信息状态
        """
        if not t_type:
            raise BadRequestException("the param t_type muse be not null")
        if t_type == "deployment":
            req_uri = GET_DEPLOYMENT_TASK_URI.format(taskId=tid)
        elif t_type == "job":
            req_uri = GET_JOB_TASK_URI.format(taskId=tid)
        else:
            raise BadRequestException("unsupport t_type")

        resp_data = self.request_get(req_uri, headers=self.headers)

        if resp_data[0] == 200:
            return {"status": resp_data[0], "msg": "success", "data": json.loads(resp_data[1])}
        else:
            return {"status": 500, "msg": "failed", "data": json.loads(resp_data[1]).get("msg")}


    def create_deployment(self, params, req_uri=CREATE_DEPLOYMENT_URI):
        """
        function: 创建deployment资源
        :param content: json_schema
        """
        try:
            params = json.dumps(params)
        except Exception as e:
            raise APIException(f"request params error :{e}")
        resp_data = self.request_post(req_uri, body=params, headers=self.headers)

        if resp_data[0] == 200:
            return {"status": resp_data[0], "msg": "success", "data": json.loads(resp_data[1])}
        else:
            return {"status": 500, "msg": "failed", "data": json.loads(resp_data[1]).get("msg")}

    def create_job(self, params, req_uri=CREATE_JOB_URI):
        """
        function: 创建job资源
        :param content: json_schema
        """
        try:
            params = json.dumps(params)
        except Exception as e:
            raise APIException(f"request params error :{e}")
        resp_data = self.request_post(req_uri, body=params, headers=self.headers)

        if resp_data[0] == 200:
            return {"status": resp_data[0], "msg": "success", "data": json.loads(resp_data[1])}
        else:
            return {"status": 500, "msg": "failed", "data": json.loads(resp_data[1]).get("msg")}

    def cancel_task(self, tid, req_uri=CANCEL_TASK_URI):
        """
        function: 取消排队中的任务
        """
        req_uri = req_uri.format(taskId=tid)
        resp_data = self.request_post(req_uri, headers=self.headers)

        if resp_data[0] == 200:
            return {"status": resp_data[0], "msg": "success", "data": json.loads(resp_data[1])}
        else:
            return {"status": 500, "msg": "failed", "data": json.loads(resp_data[1]).get("msg")}

    def stop_task(self, tid, req_uri=STOP_TASK_URI):
        """
        function: 停止运行状态的任务
        """
        req_uri = req_uri.format(taskId=tid)
        resp_data = self.request_post(req_uri, headers=self.headers)

        if resp_data[0] == 200:
            return {"status": resp_data[0], "msg": "success", "data": json.loads(resp_data[1])}
        else:
            return {"status": 500, "msg": "failed", "data": json.loads(resp_data[1]).get("msg")}

    def restart_task(self, tid, req_uri=RESTART_TASK_URI):
        """
        function: 重新启动停止状态的任务, 当前只支持重启deployment类型的任务
        """
        req_uri = req_uri.format(taskId=tid)
        resp_data = self.request_post(req_uri, headers=self.headers)

        if resp_data[0] == 200:
            return {"status": resp_data[0], "msg": "success", "data": json.loads(resp_data[1])}
        else:
            return {"status": 500, "msg": "failed", "data": json.loads(resp_data[1]).get("msg")}

    def delete_task(self, tid, req_uri=DELETE_TASK_URI):
        """
        function: 删除资源
        """
        req_uri = req_uri.format(taskId=tid)
        resp_data = self.request_post(req_uri, headers=self.headers)

        if resp_data[0] == 200:
            return {"status": resp_data[0], "msg": "success", "data": json.loads(resp_data[1])}
        else:
            return {"status": 500, "msg": "failed", "data": json.loads(resp_data[1]).get("msg")}

    def delete_tasks_of_namespace(self, space_name, req_uri=DELETE_TASKS_OF_NAMESPACE_URI):
        """
        function: 删除指定namespace下的资源任务
        """
        req_uri = req_uri.format(namespace=space_name)
        resp_data = self.request_post(req_uri, headers=self.headers)

        if resp_data[0] == 200:
            return {"status": resp_data[0], "msg": "success", "data": json.loads(resp_data[1])}
        else:
            return {"status": 500, "msg": "failed", "data": json.loads(resp_data[1]).get("msg")}


schedule_client = DapScheduleClient()
