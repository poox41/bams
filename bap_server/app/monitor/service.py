import logging
import json
from copy import deepcopy

import pystache
import requests

from app.config.common import config
from app.settings.models import Settings
from app.scheduler.models import TaskModel, TaskStatusEnum
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import BadRequestException, NotFoundException
from flask_babel import lazy_gettext as gettext

LOG = logging.getLogger(__name__)


def node_gpu_pod_count(space_id, node, master_id, start, end, step):
    # 先查询该节点所有的gpu,使用node-exporter的dcgm_gpu_utilization，会将该节点所有的gpu返回
    # 然后查询节点以gpu分组求count,替换exporter的dcgm_gpu_utilization的值
    headers = {"Content-Type": "application/json"}
    dcgm_gpu_utilization_query = """dcgm_gpu_utilization{instance=~"__node__.*"}""".replace("__node__", node)
    url_dcgm_gpu_utilization = (
        f"http://{master_id}/api/v1/query_range?query={dcgm_gpu_utilization_query}&start={start}&end={end}&step={step}"
    )
    monitor_dcgm_gpu_utilization = requests.get(url_dcgm_gpu_utilization, headers=headers).json()["data"]

    gpu_pod_count_query = """count by (gpu_id) (container_gpu_util{instance=~"__node__.*"})""".replace("__node__", node)
    url_gpu_pod_count_query = (
        f"http://{master_id}/api/v1/query_range?query={gpu_pod_count_query}&start={start}&end={end}&step={step}"
    )
    monitor_gpu_pod_count = requests.get(url_gpu_pod_count_query, headers=headers).json()["data"]
    for item in monitor_dcgm_gpu_utilization["result"]:
        change_index = -1
        # 替换掉metric名称
        item["metric"]["__name__"] = "gpu_pod_count"

        for count_item in monitor_gpu_pod_count["result"]:
            if count_item["metric"]["gpu_id"] == item["metric"]["uuid"]:

                # 替换掉metric的values
                m = {}
                # 将所有时间戳作为字典的key，value为0初始化字典
                for t in item["values"]:
                    m[t[0]] = "0"
                for val in count_item["values"]:
                    m[val[0]] = val[1]
                l = []
                for key in m:
                    l.append([key, m[key]])
                item["values"] = l
                break
        else:
            item["values"] = []
    return monitor_dcgm_gpu_utilization


def serving_monitor(namespace, serving, start, end, step):
    data = {}
    data["namespace"] = serving.space.name
    data["serving"] = "serving-" + serving.name + ".*"
    data["uri_prefix"] = "/serving" + serving.id + ".*"
    headers = {"Content-Type": "application/json"}
    master_id = config.PROMETHEUS_API
    cpu_query = """sum(rate(container_cpu_usage_seconds_total{namespace=~"{{namespace}}",pod_name=~"{{serving}}"}[1m])) by (pod_name, namespace,container_name) / (sum(container_spec_cpu_quota{namespace=~"{{namespace}}",pod_name=~"{{serving}}"}/100000) by (pod_name, namespace,container_name))*100"""
    cpu_query = pystache.render(cpu_query, data)
    url_cpu = f"http://{master_id}/api/v1/query_range?query={cpu_query}&start={start}&end={end}&step={step}"

    memory_query = """sum(container_memory_rss{namespace=~"{{namespace}}",pod_name=~"{{serving}}"}) / sum(container_spec_memory_limit_bytes{namespace=~"{{namespace}}",pod_name=~"{{serving}}"})*100"""
    memory_query = pystache.render(memory_query, data)
    url_memory = f"http://{master_id}/api/v1/query_range?query={memory_query}&start={start}&end={end}&step={step}"
    gpu_util_query = """container_gpu_util{namespace=~"{{namespace}}",container_name=~"{{serving}}"}"""
    gpu_util_query = pystache.render(gpu_util_query, data)
    url_gpu = f"http://{master_id}/api/v1/query_range?query={gpu_util_query}&start={start}&end={end}&step={step}"

    gpu_memory_query = """container_gpu_memory_used{namespace=~"{{namespace}}",container_name=~"{{serving}}"} / container_gpu_memory_total{namespace=~"{{namespace}}",container_name=~"{{serving}}"}*100"""
    gpu_memory_query = pystache.render(gpu_memory_query, data)
    url_gpu_memory = (
        f"http://{master_id}/api/v1/query_range?query={gpu_memory_query}&start={start}&end={end}&step={step}"
    )

    network_in_query = (
        """sum(rate(container_network_receive_bytes_total{namespace=~"{{namespace}}",pod_name=~"{{serving}}"}[20s]))"""
    )
    network_in_query = pystache.render(network_in_query, data)
    url_network_in = (
        f"http://{master_id}/api/v1/query_range?query={network_in_query}&start={start}&end={end}&step={step}"
    )

    network_out_query = (
        """sum(rate(container_network_transmit_bytes_total{namespace=~"{{namespace}}",pod_name=~"{{serving}}"}[20s]))"""
    )
    network_out_query = pystache.render(network_out_query, data)
    url_network_out = (
        f"http://{master_id}/api/v1/query_range?query={network_out_query}&start={start}&end={end}&step={step}"
    )

    qps_query = """sum(increase(nginx_http_requests_uri_total{uri=~"{{uri_prefix}}",status="200"}[10s]))"""
    qps_query = pystache.render(qps_query, data)
    url_qps_query = f"http://{master_id}/api/v1/query_range?query={qps_query}&start={start}&end={end}&step={step}"

    request_total = """sum(nginx_http_requests_uri_total{uri=~"{{uri_prefix}}",status="200"})"""
    request_total = pystache.render(request_total, data)
    url_request_total = (
        f"http://{master_id}/api/v1/query_range?query={request_total}&start={start}&end={end}&step={step}"
    )

    LOG.info(url_cpu)
    LOG.info(url_memory)
    LOG.info(url_gpu)
    LOG.info(url_gpu_memory)
    LOG.info(url_network_in)
    LOG.info(url_network_out)
    LOG.info(url_qps_query)
    LOG.info(url_request_total)

    monitor_cpu = requests.get(url_cpu, headers=headers).json()["data"]
    monitor_memory = requests.get(url_memory, headers=headers).json()["data"]
    monitor_gpu = requests.get(url_gpu, headers=headers).json()["data"]
    monitor_gpu_memory = requests.get(url_gpu_memory, headers=headers).json()["data"]
    monitor_network_in = requests.get(url_network_in, headers=headers).json()["data"]
    monitor_network_out = requests.get(url_network_out, headers=headers).json()["data"]
    # monitor_request_total = requests.get(url_request_total, headers=headers).json()['data']
    monitor_request_total = get_serving_total_request_data(master_id, request_total, start, end, step)
    # monitor_qps = requests.get(url_qps_query, headers=headers).json()['data']
    # 由于prometheus的rate()和increase()函数的不准确，所以计算qps由python端代码计算
    monitor_qps = get_qps_data(master_id, request_total, start, end, step)

    results = {
        "monitor_cpu": monitor_cpu,
        "monitor_memory": monitor_memory,
        "monitor_gpu": monitor_gpu,
        "monitor_gpu_memory": monitor_gpu_memory,
        "monitor_network_in": monitor_network_in,
        "monitor_network_out": monitor_network_out,
        "monitor_qps": monitor_qps,
        "monitor_request_total": monitor_request_total,
    }
    return results


def get_task_num(is_node="0", node_ip=""):
    total_task_num = 0
    running_task_num = 0
    with sqlalchemy_session() as session:
        # 集群任务概览
        if is_node == "0":
            total_tasks = session.query(TaskModel).filter().all()
            total_task_num = len(total_tasks)
            running_tasks = session.query(TaskModel).filter(TaskModel.task_status == TaskStatusEnum.Running).all()
            running_task_num = len(running_tasks)
        # 节点任务概览
        elif is_node == "1":
            pass
    return {"running_task_num": running_task_num, "total_task_num": total_task_num}


def get_gpu_num(is_node="0", node_ip=""):
    total_gpu_num = 0
    using_gpu_num = 0
    with sqlalchemy_session() as session:
        # 集群GPU概览
        if is_node == "0":
            setting = (
                session.query(Settings)
                .filter(
                    Settings.config_type == "PLATFORM_RESOURCES",
                    Settings.config_key == "GPU",
                )
                .first()
            )
            total_gpu_num = int(setting.config_value) if setting else 0

            running_tasks = (
                session.query(TaskModel)
                .filter(TaskModel.task_status.in_([TaskStatusEnum.Running, TaskStatusEnum.Pending]))
                .all()
            )

            if running_tasks:
                for task in running_tasks:
                    if task.task_config:
                        task_config = task.task_config
                        # 兼容部分配置文件是json格式的str类型
                        if isinstance(task.task_config, str):
                            task_config = json.loads(task.task_config)
                        # 现在是单容器, 多容器时资源需要累加
                        used_gpu = (
                            task_config.get("containers", [{}])[0].get("resource", {}).get("request", {}).get("gpu", 0)
                        )
                        using_gpu_num += used_gpu
        # 节点GPU概览
        elif is_node == "1":
            pass

    return {"total_gpu_num": total_gpu_num, "using_gpu_num": using_gpu_num}


def get_qps_data(master_id, request_total, start, end, step):
    """
    思路: 先请求request_total，但是多请求一个(start-step)的数据,拥有后面计算真正的第一个点的数据
    然后，先请求request_total从monitor_request_total[1]开始的每个时间点的值减去前一个时间点的值,得到两个时间点的差值，作为qps的值
    :param master_id:
    :param request_total:
    :param start:
    :param end:
    :param step:
    :return:
    """
    start = str(float(start) - float(step))
    monitor_request_total = get_serving_total_request_data(master_id, request_total, start, end, step)
    qps_data = monitor_request_total
    values = []
    if not monitor_request_total["result"]:
        return qps_data
    total_values = monitor_request_total["result"][0]["values"]
    for i in range(0, len(total_values) - 1):
        item = []
        item.append(total_values[i + 1][0])
        item.append(str(float(total_values[i + 1][1]) - float(total_values[i][1])))
        values.append(item)
    qps_data["result"][0]["values"] = values
    return qps_data


def get_serving_total_request_data(master_id, request_total, start, end, step):
    # 由于prometheus返回数据时，不存在数据的时间段时不会返回任何数据(包括时时间戳)，所以它返回的数组长度并不是固定的，有时会少一部分时间戳
    # 由于前台需要，所以我们会将短时间戳的数据放入长时间戳的数组里
    # 自己构建timestamp数组，计算下标替换数据
    size = int((float(end) - float(start)) / float(step))
    headers = {"Content-Type": "application/json"}
    url_request_total = (
        f"http://{master_id}/api/v1/query_range?query={request_total}&start={start}&end={end}&step={step}"
    )
    monitor_request_total = requests.get(url_request_total, headers=headers).json()["data"]
    values_data = []
    for i in range(0, size + 1):
        values_data.append([float(start) + (i * float(step)), "0"])
    if monitor_request_total["result"]:
        for total_v in monitor_request_total["result"][0]["values"]:
            values_data[int((total_v[0] - float(start)) / float(step))] = total_v
        monitor_request_total["result"][0] = {"values": values_data}
    else:
        monitor_request_total["result"].append({"values": values_data})
    # 检查一遍，如果有后面的值小于前面的值，那么后面的值就等于前面的值
    for j in range(1, len(monitor_request_total["result"][0]["values"])):
        if monitor_request_total["result"][0]["values"][j][1] < monitor_request_total["result"][0]["values"][j - 1][1]:
            monitor_request_total["result"][0]["values"][j][1] = monitor_request_total["result"][0]["values"][j - 1][1]
    return monitor_request_total
