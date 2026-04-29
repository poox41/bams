import logging
from copy import deepcopy

import requests

from app.config.common import config
from app.utils.api_exception import BadRequestException, NotFoundException
from flask_babel import lazy_gettext as gettext

LOG = logging.getLogger(__name__)


def pod_normal_monitor(pod, container, start, end, step):
    master_id = config.PROMETHEUS_API
    req_info = ""
    if float(start) > float(end):
        raise BadRequestException("end must bigger than start")

    headers = {"Content-Type": "application/json"}

    worker_count_query = """count(container_cpu_usage_seconds_total{pod="__pod__",container=~"__name__"})""".replace(
        "__name__", container
    ).replace("__pod__", pod)
    url_worker_count = (
        f"http://{master_id}/api/v1/query_range?query={worker_count_query}&start={start}&end={end}&step={step}"
    )

    cpu_query = """avg(sum(rate(container_cpu_usage_seconds_total{pod="__pod__", container=~"__name__"}[1m])) by (pod, namespace,container) / (sum(container_spec_cpu_quota{container=~"__name__"}/100000) by (pod, namespace,container))*100)""".replace(
        "__name__", container
    ).replace(
        "__pod__", pod
    )
    url_cpu = f"http://{master_id}/api/v1/query_range?query={cpu_query}&start={start}&end={end}&step={step}"

    memory_query = """avg(container_memory_rss{pod="__pod__", container=~"__name__"} / container_spec_memory_limit_bytes{container=~"__name__"}*100)""".replace(
        "__name__", container
    ).replace(
        "__pod__", pod
    )
    url_memory = f"http://{master_id}/api/v1/query_range?query={memory_query}&start={start}&end={end}&step={step}"
    gpu_util_query = """avg(DCGM_FI_DEV_GPU_UTIL{pod="__pod__", container=~".*__name__"})""".replace(
        "__name__", container
    ).replace("__pod__", pod)
    url_gpu = f"http://{master_id}/api/v1/query_range?query={gpu_util_query}&start={start}&end={end}&step={step}"
    gpu_memory_query = """avg(DCGM_FI_DEV_MEM_COPY_UTIL{pod="__pod__", container=~".*__name__"})""".replace(
        "__name__", container
    ).replace("__pod__", pod)
    url_gpu_memory = (
        f"http://{master_id}/api/v1/query_range?query={gpu_memory_query}&start={start}&end={end}&step={step}"
    )

    network_in_query = """sum(rate(container_network_receive_bytes_total{pod=~".*__name__"}[10s]))""".replace(
        "__name__", pod
    )
    network_out_query = """sum(rate(container_network_transmit_bytes_total{pod=~".*__name__"}[10s]))""".replace(
        "__name__", pod
    )
    url_network_in = (
        f"http://{master_id}/api/v1/query_range?query={network_in_query}&start={start}&end={end}&step={step}"
    )
    url_network_out = (
        f"http://{master_id}/api/v1/query_range?query={network_out_query}&start={start}&end={end}&step={step}"
    )

    LOG.info("---------monitor-----------")
    LOG.info(url_worker_count)
    LOG.info(url_cpu)
    LOG.info(url_memory)
    LOG.info(url_gpu)
    LOG.info(url_gpu_memory)
    LOG.info(url_network_in)
    LOG.info(url_network_out)

    monitor_worker_count = requests.get(url_worker_count, headers=headers).json()["data"]
    monitor_worker_count = deal_null_time(monitor_worker_count, start, end, step)
    monitor_cpu = requests.get(url_cpu, headers=headers).json()["data"]
    monitor_memory = requests.get(url_memory, headers=headers).json()["data"]
    monitor_gpu = requests.get(url_gpu, headers=headers).json()["data"]
    monitor_gpu_memory = requests.get(url_gpu_memory, headers=headers).json()["data"]
    monitor_network_in = requests.get(url_network_in, headers=headers).json()["data"]
    monitor_network_out = requests.get(url_network_out, headers=headers).json()["data"]
    results = {
        "monitor_worker_count": monitor_worker_count,
        "monitor_cpu": monitor_cpu,
        "monitor_memory": monitor_memory,
        "monitor_gpu": monitor_gpu,
        "monitor_gpu_memory": monitor_gpu_memory,
        "monitor_network_in": monitor_network_in,
        "monitor_network_out": monitor_network_out,
    }

    return results, 200


def deal_null_time(data, start, end, step):
    result_values = []
    for monitor_data in data["result"]:

        for i in range(int((float(end) - float(start)) / float(step) + 1)):
            result_values.append([float(start) + i * float(step), "0"])
        for value in monitor_data["values"]:
            result_values[int((value[0] - float(start)) / float(step))] = [value[0], value[1]]
        monitor_data["values"] = result_values
    return data
