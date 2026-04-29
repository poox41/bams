#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/4/16 下午5:39
"""

import logging

from app.unit_tests.common import BaseTestCase

LOG = logging.getLogger(__name__)


class ThemeTestCase(BaseTestCase):
    def setUp(self):
        self.create_test_app()

    def test_theme(self):
        status, test_theme = self.put('/v1/settings/theme',
                                      {
                                          "name": "test",
                                          "logo": "xxx",
                                          "xxx": "xxx",
                                      })
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'name', "test")

        status, test_theme2 = self.get('/v1/settings/theme')
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme2, 'name', "test")

    def test_sso(self):
        status, test_theme = self.get('/v1/settings/sso')
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'enable_local_login')

        status, test_theme = self.put('/v1/settings/sso',
                                      {
                                          "enable_local_login": True,
                                      })
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'enable_local_login', True)

        status, test_theme2 = self.get('/v1/settings/sso')
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'enable_local_login', True)

    def test_system(self):
        status, test_theme = self.get('/v1/settings/system')
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'PLATFORM_HOST')

        status, test_theme = self.put('/v1/settings/system',
                                      {
                                          "PLATFORM_HOST": "http://127.0.0.1:8000",
                                      })
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'PLATFORM_HOST', "http://127.0.0.1:8000")

        status, test_theme2 = self.get('/v1/settings/system')
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'PLATFORM_HOST', "http://127.0.0.1:8000")
