#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/12/24 7:39 PM
"""
import logging

from app.unit_tests.common import BaseTestCase
from app.config.common import config

LOG = logging.getLogger(__name__)
from app.k8s_client.k8s_client import create_from_yaml, delete_from_yaml, get_pod_by_label, get_from_yaml


class TestBaseFunc(BaseTestCase):

    def test_create_from_yaml(self):
        with open('./test_data/k8s_client_test.yaml') as f:
            ps_tempplate_yaml = f.read()
            create_from_yaml(ps_tempplate_yaml)

    def test_get_pod_by_label(self):
        pod = get_pod_by_label('app', 'k8s-client-test', multiple=False)
        self.assertIsNotNone(pod)
        self._assertxDictContainsEqual(pod.metadata.labels, 'app', 'k8s-client-test')

    def test_get_from_yaml(self):
        with open('./test_data/k8s_client_test.yaml') as f:
            ps_tempplate_yaml = f.read()
            results = get_from_yaml(ps_tempplate_yaml)
        self.assertIsNotNone(results)
        self._assertxDictContainsEqual(results, 'app', 'k8s-client-test')

    def test_delete_from_yaml(self):
        with open('./test_data/k8s_client_test.yaml') as f:
            ps_tempplate_yaml = f.read()
            delete_from_yaml(ps_tempplate_yaml)
