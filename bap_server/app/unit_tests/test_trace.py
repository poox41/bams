#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/21 下午7:02
"""

import logging
from unittest import TestCase

LOG = logging.getLogger(__name__)
from app.config.common import config
import requests
from app.metrics.monitor import trace_request_headers


class TraceTestCase(TestCase):
    def test_trace_request(self):
        res = requests.get(config.PLATFORM_HOST, headers=trace_request_headers())
        self.assertEqual(200, res.status_code)
        res = requests.get(config.PLATFORM_HOST, headers=trace_request_headers({"test": "test"}))
        self.assertEqual(200, res.status_code)
