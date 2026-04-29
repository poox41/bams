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
import os

LOG = logging.getLogger(__name__)
from app.config.common import config


class FlaskrTestCase(TestCase):
    def testconfig(self):
        self.assertEqual(config.CONFIG_NAME, os.getenv('CONFIG_NAME','DEV'))
        config.get_config('PROD')
        self.assertEqual(config.CONFIG_NAME, 'PROD')
        config.get_config()
        self.assertEqual(config.CONFIG_NAME, os.getenv('CONFIG_NAME','DEV'))
