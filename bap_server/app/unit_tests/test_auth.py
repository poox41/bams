#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/4/19 上午11:28
"""

import base64
import logging

from app.unit_tests.common import BaseTestCase

LOG = logging.getLogger(__name__)


class FlaskrTestAuth(BaseTestCase):
    def setUp(self):
        self.create_test_app()

    def test_create_user_apikey_and_auth(self):
        status, test_user_openapi_key = self.post('/v1/user/apikeys', {"name": "test_user_apikey_test1"})
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_user_openapi_key, 'name', "test_user_apikey_test1")
        self.assertxDictContainsEqual(test_user_openapi_key, 'secert_key')
        self.assertxDictContainsEqual(test_user_openapi_key, 'access_key')

        token = test_user_openapi_key.get('access_key') + ':' + test_user_openapi_key.get('secert_key')
        headers = {'content_type': 'application/json',
                   'authorization': 'Basic {}'.format(
                       base64.encodebytes(token.encode('utf-8')).decode('utf-8').replace("\n", ""))}
        status, result = self.get('/v1/user/info', headers=headers, check_status=False)
        self.assertEqual(status, 403)
        self.assertTrue("you have no access to api" in result['error_info'])

        status, result = self.delete(f'/v1/user/apikeys/{test_user_openapi_key.get("id")}')
        self.assertEqual(status, 204)
