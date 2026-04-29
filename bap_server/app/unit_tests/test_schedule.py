#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/12/25 2:00 PM
"""
import logging

from app.unit_tests.common import BaseTestCase
from app.config.common import config

LOG = logging.getLogger(__name__)
from app.schedule.schedule import trainingSchedule, Resource
from app.frameworks.models import FrameWorkModel


class TestBaseFunc(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.framework = FrameWorkModel(
            name="TensorFlow",
            parameter={
                "ps": {
                    "image": config.REGISTRY + "dap_tensorflow:latest",
                },
                "worker": {
                    "image": config.REGISTRY + "dap_tensorflow:latest",
                }
            },
            description="TensorFlow是一个采用数据流图(data flow graphs),用于数值计算的开源软件库"
        )
        self.framework.code = "tensorflow"

    def test_create(self):
        trainingSchedule.create_training('9', self.framework,
                                         'python tf.py --ps_hosts=$(PS_HOSTS) --worker_hosts=$(WORKER_HOSTS) --job_name=$(JOB_NAME) --task_index=$(TASK_INDEX)',
                                         [Resource(1, "1000", 0, 2), ], code_dir='/nfs/zzg/code',
                                         result_dir='/nfs/zzg/result', dataset_dir='/nfs/zzg/dataset')

    def test_delete(self):
        trainingSchedule.delete_training('8',force=True)

    def test_get(self):
        training_job=trainingSchedule.get_training('8')
        self.assertIsNotNone(training_job)
