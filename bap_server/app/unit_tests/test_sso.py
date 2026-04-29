#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/4/16 下午5:39
"""

import logging
import time

import jwt

from app.sso.models import SSOIdentityProvider
from app.storage.database import db
from app.unit_tests.common import BaseTestCase

LOG = logging.getLogger(__name__)


class SSOTestCase(BaseTestCase):
    def setUp(self):
        self.test_sso_name = 'test_sso'
        self.create_test_app()
        db.session.query(SSOIdentityProvider).filter(SSOIdentityProvider.name == self.test_sso_name).delete()

    def test_sso(self):
        status, test_sso = self.post('/v1/settings/sso/identity-provider',
                                     {
                                         "login_url": "http://baidu.com",
                                         "name": self.test_sso_name
                                     })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_sso, 'name', self.test_sso_name)
        self.assertxDictContainsEqual(test_sso, 'secret_key')

        payload = {"username": "admin", "expired_at": int(time.time()) + 36000}
        encoded = jwt.encode(payload, test_sso.get("secret_key"), algorithm='HS256')

        status, result = self.post(f'/v1/sso_login', {"identity_provider_id": self.test_sso_name,
                                                      "sso_token": encoded.decode("utf-8")})
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(result, 'token')

        status, result = self.get(f'/v1/settings/sso/identity-provider/{test_sso.get("id")}')
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(result, 'name', self.test_sso_name)

        status, test_theme = self.delete(f'/v1/settings/sso/identity-provider/{test_sso.get("id")}')
        self.assertEqual(status, 204)
