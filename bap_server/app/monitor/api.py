from flask import Blueprint

from app.monitor.view import (
    node_gpu_pod_count_view,
    pod_monitor_view,
    serving_monitor_view,
    get_task_num_view,
    get_gpu_num_view,
)
from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper

monitor_management = Blueprint("monitor_management", __name__)

monitor_management.add_url_rule(
    rule="/v1/spaces/<space_id>/monitor/node/<node>",
    view_func=ViewFuncWarpper(
        node_gpu_pod_count_view,
        description="节点每个gpu运行的pod数量",
        header=None,
        responses={
            "200": {"schema": dict, "description": "添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=[
            "monitor",
        ],
    ),
    methods=["GET"],
)

monitor_management.add_url_rule(
    rule="/v1/spaces/<space>/monitor/serving/<serving_id>",
    view_func=ViewFuncWarpper(
        serving_monitor_view,
        description="serving 监控",
        header=None,
        responses={
            "200": {"schema": dict, "description": "添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=[
            "monitor",
        ],
    ),
    methods=["GET"],
)

monitor_management.add_url_rule(
    rule="/v1/spaces/monitor/task",
    view_func=ViewFuncWarpper(
        get_task_num_view,
        description="任务数监控",
        header=None,
        responses={
            "200": {"schema": dict, "description": "获取成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=[
            "monitor",
        ],
    ),
    methods=["GET"],
)

monitor_management.add_url_rule(
    rule="/v1/spaces/monitor/gpu",
    view_func=ViewFuncWarpper(
        get_gpu_num_view,
        description="GPU数监控",
        header=None,
        responses={
            "200": {"schema": dict, "description": "获取成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=[
            "monitor",
        ],
    ),
    methods=["GET"],
)

monitor_management.add_url_rule(
    rule="/v1/spaces/<space_id>/monitor/pod/<pod_name>/container/<container_name>",
    view_func=ViewFuncWarpper(
        pod_monitor_view,
        description="pod监控",
        header=None,
        responses={
            "200": {"schema": dict, "description": "获取成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=[
            "monitor",
        ],
    ),
    methods=["GET"],
)
