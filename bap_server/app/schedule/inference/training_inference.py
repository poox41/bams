#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/12/24 12:47 PM
"""


class Status:
    """
    A little class to store the state of Jobs and Tasks
    It's pickle-able!
    """

    # Enum-like attributes

    INIT = "INIT"
    WAIT = "WAIT"
    RUN = "RUN"
    DONE = "DONE"
    ABORT = "ABORT"
    ERROR = "ERROR"

    def __init__(self, val):
        self.set_dict(val)

    def __str__(self):
        return self.val

    # Pickling

    def __getstate__(self):
        return self.val

    def __setstate__(self, state):
        self.set_dict(state)

    # Operators

    def __eq__(self, other):
        if type(other) == type(self):
            return self.val == other.val
        elif type(other) == str:
            return self.val == other
        else:
            return False

    def __ne__(self, other):
        if type(other) == type(self):
            return self.val != other.val
        elif type(other) == str:
            return self.val != other
        else:
            return True

    # Member functions

    def set_dict(self, val):
        self.val = val
        if val == self.INIT:
            self.name = "Initialized"
            self.css = "warning"
        elif val == self.WAIT:
            self.name = "Waiting"
            self.css = "warning"
        elif val == self.RUN:
            self.name = "Running"
            self.css = "info"
        elif val == self.DONE:
            self.name = "Done"
            self.css = "success"
        elif val == self.ABORT:
            self.name = "Aborted"
            self.css = "warning"
        elif val == self.ERROR:
            self.name = "Error"
            self.css = "danger"
        else:
            self.name = "?"
            self.css = "default"

    def is_running(self):
        return self.val in (self.INIT, self.WAIT, self.RUN)


class Resource:
    gpu = 0
    memory = 0
    cpu = 0
    num = 0
    role = "worker"
    request_cpu = 0.25
    request_memory = "500Mi"

    def __init__(self, cpu, memory, gpu, num, role="worker", request_cpu=0.25, request_memory="500Mi"):
        self.cpu = cpu
        self.memory = memory
        self.gpu = gpu
        self.num = num
        self.role = role
        self.request_cpu = request_cpu
        self.request_memory = request_memory


class TrainingInference:
    _name = "tensorflow"

    def name(self):
        return self._name

    def get_training(self, training_id):
        """

        :param training_id:
        :return:
        """
        return {
            "training_id": "training_id",
            "status": "started",  # running/finished,failed
        }
        raise NotImplementedError("Implement me!")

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
        :param kwargs:
        :return:
        """

        raise NotImplementedError("Implement me!")

    def delete_training(self, training_id):
        raise NotImplementedError("Implement me!")
