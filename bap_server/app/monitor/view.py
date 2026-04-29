from app.config.common import config
from app.auth.auth import require_platform_admin
from app.monitor.monitor import pod_normal_monitor
from app.monitor.service import node_gpu_pod_count, get_task_num, get_gpu_num
from flask import request, g

from app.utils.api_exception import BadRequestException


def node_gpu_pod_count_view(space_id, node):
    master_id = config.PROMETHEUS_API
    start = str(request.args["start"])
    end = str(request.args["end"])
    step = str(request.args["step"])
    return node_gpu_pod_count(space_id, node, master_id, start, end, step)


def serving_monitor_view(space, serving_id):
    start = str(request.args["start"])
    end = str(request.args["end"])
    step = str(request.args["step"])
    return {}


def get_task_num_view():
    require_platform_admin()
    is_node = request.args.get("is_node") or "0"
    node_ip = request.args.get("node_ip")
    return get_task_num(is_node=is_node, node_ip=node_ip)


def get_gpu_num_view():
    require_platform_admin()
    is_node = request.args.get("is_node") or "0"
    node_ip = request.args.get("node_ip")

    return get_gpu_num(is_node=is_node, node_ip=node_ip)


def pod_monitor_view(space_id, pod_name, container_name):
    start = str(request.args.get("start"))
    end = str(request.args.get("end"))
    step = str(request.args.get("step"))

    if float(start) > float(end):
        raise BadRequestException("end must bigger than start")

    return pod_normal_monitor(pod_name, container_name, start, end, step)
