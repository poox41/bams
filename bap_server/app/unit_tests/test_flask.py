#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/21 下午7:02
"""
import logging

from app.unit_tests.common import BaseTestCase

LOG = logging.getLogger(__name__)


class TestBaseFunc(BaseTestCase):
    def testAssertxDictContainsEqual(self):
        test_dict = {"a": 1, "b": {"c": 1, "d": [1, 2], "e": {"f": 1, "g": 1}}}
        self.assertxDictContainsEqual(test_dict, "a", 1)
        self.assertxDictNotContainsEqual(test_dict, "b", 1)
        self.assertxDictContainsEqual(test_dict, "c", 1)
        self.assertxDictContainsEqual(test_dict, "d", [1, 2])
        self.assertxDictNotContainsEqual(test_dict, "e", 1)
        self.assertxDictContainsEqual(test_dict, "f", 1)
        self.assertxDictNotContainsEqual(test_dict, "g", 0)
        self.assertxDictNotContainsEqual(test_dict, "h", 1)


class ExceptionTestCase(BaseTestCase):

    def setUp(self):
        from app.unit_tests.api_view import setUpExceptionApiView
        setUpExceptionApiView(self.get_before_run_test_app())
        self.create_test_app()

    def testException(self):
        status, data = self.get('/v1/test_exception/1', check_status=False)
        self.assertEqual(status, 500)
        self.assertxDictContainsEqual(data, 'error_type')
        self.assertxDictContainsEqual(data, 'error_info', 'test exception')

        status, data = self.get('/v1/test_exception/2', check_status=False)
        self.assertEqual(status, 400)
        self.assertxDictContainsEqual(data, 'error_type')
        self.assertxDictContainsEqual(data, 'error_info', 'test BadRequest')

        status, data = self.get('/v1/test_exception/3', check_status=False)
        self.assertEqual(status, 404)
        self.assertxDictContainsEqual(data, 'error_type')
        self.assertxDictContainsEqual(data, 'error_info', 'test api exception')


class ApiViewTestCase(BaseTestCase):

    def setUp(self):
        from app.unit_tests.api_view import setUp_demo_api
        setUp_demo_api(self.get_before_run_test_app())
        self.create_test_app()

    def testApiView(self):
        status, data = self.get('/v1/test_demo', check_status=False)
        self.assertEqual(status, 200)
        status, data = self.post('/v1/test_demo', check_status=False)
        self.assertEqual(status, 201)

        status, data = self.get('/v1/test_demo/1', check_status=False)
        self.assertEqual(status, 200)
        status, data = self.patch('/v1/test_demo/1', check_status=False)
        self.assertEqual(status, 200)
        status, data = self.put('/v1/test_demo/1', check_status=False)
        self.assertEqual(status, 200)
        status, data = self.delete('/v1/test_demo/1', check_status=False)
        self.assertEqual(status, 204)
