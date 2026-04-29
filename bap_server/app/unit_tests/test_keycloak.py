#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/8/16 下午4:05
"""

import logging
import unittest

from app.unit_tests.common import BaseTestCase
from app.user.user_storage_provider.keycloak import KeyCloakClient

LOG = logging.getLogger(__name__)
from app.user.server import get_user, create_user
import os
from app.user.schema import UserSchema


class KeyCloakTestCase(BaseTestCase):

    def setUp(self):
        self.create_test_app()
        self.testKeyCloakUser = get_user('testKeyCloakUser')
        if not self.testKeyCloakUser:
            self.testKeyCloakUser = create_user('testKeyCloakUser', 'testKeyCloakUser', 'testKeyCloakUser@daozzg.com')

    @unittest.skip('need KeyCloak')
    def testKeyCloak(self):
        keyCloakClient = KeyCloakClient(os.getenv('KEYCLOAK_URL', 'http://192.168.101.26:28080/auth/realms/zzg'),
                                        'test', 'test')
        user = keyCloakClient.get_users(page_start=0, page_num=1)

        self.assertEqual(len(user), 1)
        # user
        result = keyCloakClient.update_or_create_user(
            UserSchema().loads(UserSchema().dumps(self.testKeyCloakUser).data).data)
        self.assertxDictContainsEqual(result, 'username')

        # user password
        keyCloakClient.update_user_password('testKeyCloakUser', 'testKeyCloakUser')
        self.assertTrue(keyCloakClient.check_user_password('testKeyCloakUser', 'testKeyCloakUser'))
        self.assertFalse(keyCloakClient.check_user_password('testKeyCloakUser', 'error_password'))

        # group
        result = keyCloakClient.create_or_update_group({'name': 'test_group'})
        self.assertxDictContainsEqual(result, 'name', 'test_group')
        groups = keyCloakClient.get_groups()
        self.assertxDictContainsEqual(groups, 'name', 'test_group')

        # group mapper
        result = keyCloakClient.update_or_create_user(
            UserSchema().loads(UserSchema().dumps(self.testKeyCloakUser).data).data, ['test_group'])
        self.assertxDictContainsEqual(result, 'username')

        result = keyCloakClient.get_groups_of_user(self.testKeyCloakUser.name)
        self.assertxDictContainsEqual(result, 'name', 'test_group')

    @unittest.skip('need KeyCloak')
    def test_user_storage_provider(self):
        status, test_theme = self.get('/v1/settings/user_storage_provider')
        self.assertEqual(status, 200)

        status, test_theme = self.put('/v1/settings/user_storage_provider',
                                      {
                                          "type": "keycloak",
                                          "address": "http://192.168.101.26:28080",
                                          "username": "aefafdsafsadfsadfsdfsdfsadfsdfsdafs",
                                          "password": "sssssaefafdsafsadfsadfsdfsdfsadfsdfsdafs",
                                          "sync_type": "read-only",
                                          "auto_sync": "false",
                                          "auto_sync_period": "300"
                                      })
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'type', "keycloak")
        self.assertxDictContainsEqual(test_theme, 'auto_sync_period', "300")

        status, test_theme2 = self.get('/v1/settings/user_storage_provider')
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_theme, 'type', "keycloak")
        self.assertxDictContainsEqual(test_theme, 'auto_sync_period', "300")
