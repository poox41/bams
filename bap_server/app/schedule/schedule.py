#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/12/25 11:53 AM
"""
import os

import pystache
from app.config.common import config
from app.schedule.inference.training_inference import TrainingInference, Resource
import logging
from app.k8s_client.k8s_client import (
    create_from_yaml,
    delete_from_yaml,
    get_pod_by_label,
    get_from_yaml,
    available_port,
    k8s_client,
    list_priority_class,
    create_priority_class,
)
from app.storage.database import sqlalchemy_session
from .models import JobModel, PriorityClassModel
from app.utils.api_exception import NotFoundException, ConflictException
from flask_babel import lazy_gettext as gettext

LOG = logging.getLogger(__name__)


def init_priority_default():
    """
    初始化数据库中的优先级数据
    等级暂时分为 默认(10000最高) 1000高 , 100低
    默认等级给dap,jupyter等应用使用，高给高优先级队列，低给低优先级队列使用
    :return:
    """
    with sqlalchemy_session() as session:
        priorities = session.query(PriorityClassModel).all()
        if not priorities:
            default_priority = PriorityClassModel()
            default_priority.name = "dap-default-priority"
            default_priority.value = 10000
            default_priority.global_default = True
            default_priority.description = "default global priority"
            session.add(default_priority)

            high_priority = PriorityClassModel()
            high_priority.name = "dap-high-priority"
            high_priority.value = 1000
            high_priority.global_default = False
            high_priority.description = "high-priority"
            session.add(high_priority)

            low_priority = PriorityClassModel()
            low_priority.name = "dap-low-priority"
            low_priority.value = 100
            low_priority.global_default = False
            low_priority.description = "low-priority"
            session.add(low_priority)


def check_priority():
    """
    优先级抢占式调度

    等级暂时分为 默认(最高) 高 , 低
    默认等级给dap,jupyter等应用使用，高给高优先级队列，低给低优先级队列使用
    :return:
    """
    # 项目启动时，检查优先级，查询数据集
    exist_priorities = list_priority_class().items
    with sqlalchemy_session() as session:
        need_priorities = session.query(PriorityClassModel).all()

    for need_priority in need_priorities:
        for exist_priority in exist_priorities:
            if need_priority.name == exist_priority.metadata.name:
                break
        else:
            # k8里面没有该priority时
            create_priority_class(
                name=need_priority.name,
                value=need_priority.value,
                global_default=need_priority.global_default,
                description=need_priority.description,
            )


class TFTrainingSchedule(TrainingInference):
    _name = "tensorflow"

    def name(self):
        return self._name

    def _get_job(self, training_id):
        with sqlalchemy_session() as session:
            job = session.query(JobModel).filter(JobModel.training_id == training_id).first()
            if not job:
                raise NotFoundException(gettext("job with training_id {} does not exists").format(training_id))
        return job

    def get_training(self, training_id, namespace="default"):
        """

        :param training_id:
        :return:
        """
        job = self._get_job(training_id)
        pods = get_pod_by_label("dap_job_id", "dap-{}-job".format(training_id), namespace)
        data = {"training_id": "training_id", "status": "started", "pods": pods}  # running/finished,failed,ready
        all_job = 0
        finish_job = 0
        desired_pod_num = 0
        available_pod_num = 0

        # 先检查work的pod
        for pod in pods:
            pod_status = pod.status.phase
            if pod_status == "Pending":
                data["status"] = "pending"
                return data
            if pod_status == "Failed":
                data["status"] = "failed"
                return data
            desired_pod_num += 1

        # 检查所有资源
        resources = get_from_yaml(job.resource_yamls)
        for resource in resources:
            if resource.kind == "Job":
                all_job += 1
                finish_job += resource.status.succeeded if resource.status.succeeded else 0
                available_pod_num += 1
            elif resource.kind == "Deployment":
                available_pod_num += 1

        if desired_pod_num == available_pod_num:
            status = "running"
        else:
            status = "pending"

        if finish_job >= all_job:
            status = "finished"

        # TODO 取worker个数，判断wroker的每个pod是否是完成状态，如果是完成，更改状态为finished
        return {"training_id": "training_id", "status": status, "pods": pods}  # running/finished,failed,ready

    def create_training(
        self,
        training_id,
        framework,
        command_args,
        resources,
        container_dataset_dir="/dataset",
        dataset_dir="/dataset",
        container_code_dir="/code",
        code_dir="/code",
        result_dir="/result",
        container_result_dir="/result",
        namespace="default",
        priority_name="dap-low-priority",
        gpu_type="nvidia.com/gpu",
        **kwargs
    ):
        """
        :param training_id:
        :param framework:
        :param command_args:
        :param resources:
        :param container_dataset_dir:
        :param dataset_dir:
        :param container_code_dir:
        :param code_dir:
        :param result_dir:
        :param container_result_dir:
        :param namespace:
        :param priority_name:
        :param kwargs:
        :return:
        """
        with sqlalchemy_session() as session:
            job = session.query(JobModel).filter(JobModel.training_id == training_id).first()
            if job:
                raise ConflictException(gettext("job with training_id {} existed").format(training_id))
        resource_yamls = []
        ps_resource = Resource(0.75, "1500Mi", 0, 1, "ps", 0.25, "500Mi")
        worker_resource = Resource(1, "2000Mi", 0, 1)
        for resource in resources:
            if resource.role == "ps":
                ps_resource = resource
            elif resource.role == "worker":
                worker_resource = resource
        worker_app_prefix = "dap-{}-worker".format(training_id)
        ps_app_prefix = "dap-{}-ps".format(training_id)
        worker_hosts = [
            "{}{}n:2222".format(worker_app_prefix, task_index) for task_index in range(0, worker_resource.num)
        ]
        ps_hosts = ["{}{}n:2222".format(ps_app_prefix, task_index) for task_index in range(0, ps_resource.num)]

        # 如果gpu为0，使用cpu的image
        if worker_resource.gpu <= 0:
            ps_image = framework.parameter["cpu_image"]
            worker_image = framework.parameter["cpu_image"]
        else:
            ps_image = framework.parameter["ps"]["image"]
            worker_image = framework.parameter["worker"]["image"]
        # PS
        command = command_args.replace(" +", " ").split(" ")[0]
        args = command_args.replace(" +", " ").split(" ")[1:]
        tensorboard_port = available_port(count=1)

        # gpu resource
        gpu_num = 0 if ps_resource.gpu <= 0 else ps_resource.gpu
        ps_resource_gpu = gpu_type + ": " + str(gpu_num)
        # TODO 由于share GPU不支持值为0
        if gpu_type != "nvidia.com/gpu" and gpu_num == 0:
            ps_resource_gpu = ""
        # tensorboard resource
        tb_resource = config.TB_DEFAULT_RESOURCE_SIZE.split(",")
        with open("{}/{}_demo/tf-ps.yaml".format(config.FRAMEWORKS_DIR, framework.code)) as f:
            ps_tempplate_yaml = f.read()
        for task_index in range(0, ps_resource.num):
            data = {
                "TB_REQUEST_CPU": tb_resource[0],
                "TB_REQUEST_MEMORY": tb_resource[1] + "Gi",
                "TB_LIMIT_CPU": tb_resource[2],
                "TB_LIMIT_MEMORY": tb_resource[3] + "Gi",
                "REQUEST_CPU": ps_resource.request_cpu,
                "REQUEST_MEMORY": ps_resource.request_memory,
                "RESOURCE_GPU": ps_resource_gpu,
                "PRIORITY_CLASS_NAME": priority_name,
                "NAMESPACE": namespace,
                "APP_ID": "{}{}n".format(ps_app_prefix, task_index),  # 0 代表第几个，目前ps只支持一个
                "JOB_ID": "dap-{}-job".format(training_id),
                "IMAGE": ps_image,
                "PS_HOSTS": ",".join(ps_hosts),
                "WORKER_HOSTS": ",".join(worker_hosts),
                "JOB_NAME": "ps",
                "TASK_INDEX": task_index,
                "GPU_NAME": "NVIDIA_VISIBLE_DEVICES" if ps_resource.gpu <= 0 else "DAP_GPU_NUM",
                "GPU_VALUE": "none" if ps_resource.gpu <= 0 else ps_resource.gpu,
                "LIMIT_CPU": ps_resource.cpu,
                "LIMIT_MEMORY": ps_resource.memory,
                "COMMANDS": command,
                "ARGS": [
                    {"name": args[i], "first": True if i == 0 else False, "notfirst": True if i != 0 else False}
                    for i in range(0, len(args))
                ],
                # "CONTAINER_DATASET_DIR": container_dataset_dir,
                "CONTAINER_CODE_DIR": container_code_dir,
                "CONTAINER_RESULT_DIR": container_result_dir,
                # "HOST_DATASET_DIR": dataset_dir,
                "HOST_CODE_DIR": code_dir,
                "HOST_RESULT_DIR": result_dir,
                # ps 节点还需要启动tensorboard
                "TENSORBOARD_IMAGE": framework.parameter["ps"]["tensorboard_image"],
                "TENSORBOARD_COMMANDS": framework.parameter["ps"]["tensorboard_command"],
                "TENSORBOARD_ARGS": "--logdir=" + container_result_dir,
                "TENSORBOARD_PORT": tensorboard_port[0],
                "DATASET_VOLUME_MOUNTS": self.get_volume_mounts(dataset_dir, container_dataset_dir),
                "DATASET_VOLUMES": self.get_volumes(dataset_dir)
                # "HARDWARD-TYPE": config.HARDWARD_TYPE if worker_resource.gpu >= 1 else ""
            }

            LOG.debug("ps %s %s parameter %s", ps_app_prefix, task_index, data)
            resource_yamls.append(pystache.render(ps_tempplate_yaml, data))

        # worker
        with open("{}/{}_demo/tf-worker.yaml".format(config.FRAMEWORKS_DIR, framework.code)) as f:
            worker_tempplate_yaml = f.read()

        # gpu resource
        gpu_num = 0 if worker_resource.gpu <= 0 else worker_resource.gpu
        worker_resource_gpu = gpu_type + ": " + str(gpu_num)
        # TODO 由于share GPU不支持值为0
        if gpu_type != "nvidia.com/gpu" and gpu_num == 0:
            worker_resource_gpu = ""
        for task_index in range(0, worker_resource.num):
            data = {
                "REQUEST_CPU": worker_resource.request_cpu,
                "REQUEST_MEMORY": worker_resource.request_memory,
                "RESOURCE_GPU": worker_resource_gpu,
                "PRIORITY_CLASS_NAME": priority_name,
                "NAMESPACE": namespace,
                "APP_ID": "{}{}n".format(worker_app_prefix, task_index),  # 0 代表第几个，目前ps只支持一个
                "JOB_ID": "dap-{}-job".format(training_id),
                "IMAGE": worker_image,
                "PS_HOSTS": ",".join(ps_hosts),
                "WORKER_HOSTS": ",".join(worker_hosts),
                "JOB_NAME": "worker",
                "TASK_INDEX": task_index,
                "GPU_NAME": "NVIDIA_VISIBLE_DEVICES" if worker_resource.gpu <= 0 else "DAP_GPU_NUM",
                "GPU_VALUE": "none" if worker_resource.gpu <= 0 else worker_resource.gpu,
                "LIMIT_CPU": worker_resource.cpu,
                "LIMIT_MEMORY": worker_resource.memory,
                "COMMANDS": command,
                "ARGS": [
                    {"name": args[i], "first": True if i == 0 else False, "notfirst": True if i != 0 else False}
                    for i in range(0, len(args))
                ],
                # '["tf.py","--ps_hosts=$(PS_HOSTS)","--worker_hosts=$(WORKER_HOSTS)","--job_name=$(JOB_NAME)","--task_index=$(TASK_INDEX)"]',
                # "CONTAINER_DATASET_DIR": container_dataset_dir,
                "CONTAINER_CODE_DIR": container_code_dir,
                "CONTAINER_RESULT_DIR": container_result_dir,
                # "HOST_DATASET_DIR": dataset_dir,
                "HOST_CODE_DIR": code_dir,
                "HOST_RESULT_DIR": result_dir,
                "DATASET_VOLUME_MOUNTS": self.get_volume_mounts(dataset_dir, container_dataset_dir),
                "DATASET_VOLUMES": self.get_volumes(dataset_dir),
            }
            LOG.debug("worker %s %s parameter %s", worker_app_prefix, task_index, data)
            resource_yamls.append(pystache.render(worker_tempplate_yaml, data))
        with sqlalchemy_session() as session:
            job = JobModel(training_id=training_id, resource_yamls=resource_yamls)
            session.add(job)
            # TODO fixme add result
            results = create_from_yaml(resource_yamls)
        return results
        # create resource by k8s
        #

    def delete_training(self, training_id, namespace="default", force=False):
        job = self._get_job(training_id)
        # TODO fixme add result
        delete_from_yaml(job.resource_yamls, namespace, allow_not_find=force)
        with sqlalchemy_session() as session:
            job.delete()
            session.add(job)

    def get_volumes(self, mult_path):
        result = ""
        item = """      - name: dataset-{{INDEX}}
        hostPath:
          path: {{HOST_DATASET_DIR}}
"""
        dirs = mult_path.split(";")
        for i in range(len(dirs)):
            data = {"INDEX": i, "HOST_DATASET_DIR": dirs[i]}
            result = result + pystache.render(item, data)
        return result

    def get_volume_mounts(self, mult_path, container_dataset_dir):
        result = ""
        item = """          - name: dataset-{{INDEX}}
            mountPath: {{CONTAINER_DATASET_DIR}}
"""
        dirs = mult_path.split(";")
        for i in range(len(dirs)):
            tmpstrs = dirs[i].split("/")
            dirname = tmpstrs[len(tmpstrs) - 1]
            data = {"INDEX": i, "CONTAINER_DATASET_DIR": os.path.join(container_dataset_dir, dirname)}
            result = result + pystache.render(item, data)
        return result


trainingSchedule = TFTrainingSchedule()
