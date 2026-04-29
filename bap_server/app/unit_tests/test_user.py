#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/4/16 下午5:39
"""

import logging

from app.storage.database import sqlalchemy_session
from app.unit_tests.common import BaseTestCase
from app.user.models import User
from app.user.server import check_exist_user
from app.utils.api_exception import APIException

LOG = logging.getLogger(__name__)


class FlaskrTestCase(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        with sqlalchemy_session() as session:
            session.query(User).filter(User.username == "test_check_exist_user_1").delete()
            session.query(User).filter(User.username == "test_check_exist_user_2").delete()
            self.test_check_exist_user_1 = User(username="test_check_exist_user_1", phone_number='18910001111',
                                                email="test_check_exist_user_1@daocloud.io",
                                                password="test_check_exist_user_1")
            self.test_check_exist_user_2 = User(username="test_check_exist_user_2", phone_number='18910001112',
                                                email="test_check_exist_user_2@daocloud.io",
                                                password="test_check_exist_user_2")
            session.add(self.test_check_exist_user_1)
            session.add(self.test_check_exist_user_2)

    def test_check_exist_user(self):
        with self.assertRaises(APIException) as cm:
            check_exist_user(user_id=self.test_check_exist_user_1.id)
        self.assertEqual(cm.exception.status_code, 409)

        with self.assertRaises(APIException) as cm:
            check_exist_user(username=self.test_check_exist_user_1.username)
        self.assertEqual(cm.exception.status_code, 409)

        with self.assertRaises(APIException) as cm:
            check_exist_user(phone_number=self.test_check_exist_user_1.phone_number)
        self.assertEqual(cm.exception.status_code, 409)

        with self.assertRaises(APIException) as cm:
            check_exist_user(email=self.test_check_exist_user_1.email)
        self.assertEqual(cm.exception.status_code, 409)

        with self.assertRaises(APIException) as cm:
            check_exist_user(email=self.test_check_exist_user_1.email, except_user=self.test_check_exist_user_2)
            self.assertEqual(cm.exception.status_code, 409)

        self.assertFalse(
            check_exist_user(email=self.test_check_exist_user_1.email, except_user=self.test_check_exist_user_1))
