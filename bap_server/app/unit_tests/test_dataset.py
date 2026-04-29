#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: long fei
@time: 18/12.17 下午2:02
"""

import logging

from app.datasets.models import DataSet
from app.storage.database import sqlalchemy_session
from app.unit_tests.common import BaseTestCase
import time

LOG = logging.getLogger(__name__)


class TestDataset(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_space_id = "96bd1bdb-38cf-4fbd-9a1e-27f3c215da88"
        self.testdataset_name = "test0"

        with sqlalchemy_session() as session:
            dataset = session.query(DataSet).filter(DataSet.name == self.testdataset_name,
                                                    DataSet.space_id == self.test_space_id).first()
            if dataset:
                dataset.delete()
                session.add(dataset)

    def testdataset(self):
        # get 获取服务器数据集地址信息
        status, result = self.get(
            '/v1/spaces/<space_id>/dataset_address'.format(self.test_space_id),
            check_status=False)
        self.assertEqual(status, 200)
        time.sleep(3)
        # post
        status, test_dataset_test1 = self.post('/v1/spaces/{}/datasets'.format(self.test_space_id),
                                               {
                                                   "data_type": "unstructured",
                                                   "description": "test1",
                                                   "file_path": result['file_path_list'][0],
                                                   "import_method": "service",
                                                   "name": self.testdataset_name
                                               })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_dataset_test1, "name", self.testdataset_name)
        time.sleep(3)

        # get
        status, result = self.get(
            '/v1/spaces/{}/datasets/{}'.format(self.test_space_id, test_dataset_test1.get("id")),
            check_status=False)
        self.assertEqual(status, 200)
        time.sleep(3)

        # get
        status, result = self.get(
            '/v1/spaces/{}/datasets'.format(self.test_space_id), check_status=False)
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(result, "space_id", self.test_space_id)
        time.sleep(3)

        # patch
        status, test_dataser_test = self.patch(
            '/v1/spaces/{}/datasets/{}'.format(self.test_space_id, test_dataset_test1.get("id")),
            {
                "data_type": "unstructured",
                "description": "test123",
                "file_path": result[0].get("file_path"),
                "import_method": "service",
                "name": self.testdataset_name

            })
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_dataser_test, "description", "test123")
        time.sleep(3)

        status, result = self.get(
            '/v1/spaces/{}/datasets/{}'.format(self.test_space_id, test_dataset_test1.get("id")),
            check_status=False)
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(result, "space_id", self.test_space_id)

        # delete
        status, result = self.delete(
            '/v1/spaces/{}/datasets/{}'.format(self.test_space_id, test_dataset_test1.get("id")))
        self.assertEqual(status, 200)
