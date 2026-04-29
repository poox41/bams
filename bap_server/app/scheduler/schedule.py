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
    delete_from_yaml,
    get_pod_by_label,
    get_from_yaml,
)
from app.storage.database import sqlalchemy_session
from .models import TaskModel
from app.utils.api_exception import NotFoundException, ConflictException
from flask_babel import lazy_gettext as gettext

LOG = logging.getLogger(__name__)


class TFTrainingSchedule(TrainingInference):
    _name = "tensorflow"

    def name(self):
        return self._name

    def _get_job(self, training_id):
        with sqlalchemy_session() as session:
            job = session.query(TaskModel).filter(TaskModel.task_id == training_id).first()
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
