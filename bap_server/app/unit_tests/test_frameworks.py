#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: long fei
@time: 18/12.17 下午2:02
"""

import logging

from app.datasets.models import DataSetModel
from app.storage.database import sqlalchemy_session
from app.unit_tests.common import BaseTestCase
import time

LOG = logging.getLogger(__name__)


class TestFramework(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_space_id = "9c7d1064-0827-411e-90bf-30b2ab402fba"

    def testframework(self):
        # get
        status, result = self.get(
            '/v1/spaces/{}/frameworks'.format(self.test_space_id),
            check_status=False)
        self.assertEqual(status, 200)
