#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/21 下午7:02
"""

import logging

from app.organization.models import Organization
from app.space.models import Space
from app.storage.database import sqlalchemy_session
from app.unit_tests.common import BaseTestCase
from app.user.models import User

LOG = logging.getLogger(__name__)


class TestOrganization(BaseTestCase):
    def setUp(self):
        self.create_test_app()

    def testgetAll(self):
        status, data = self.get('/v1/organizations')
        assert 'name' in data[0]


class TestOrganization(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_organization_short_name = "testorganization1"
        with sqlalchemy_session() as session:
            session.query(Organization).filter(Organization.short_name == self.test_organization_short_name).delete()
            session.query(Space).filter(Space.short_name == self.test_organization_short_name).delete()

    def testOrganization(self):
        status, test_organization = self.post('/v1/organizations',
                                              {
                                                  "name": self.test_organization_short_name,
                                                  "description": "daocloud",
                                                  "short_name": self.test_organization_short_name
                                              })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_organization, 'short_name', self.test_organization_short_name)

        status, test_organization2 = self.patch(
            '/v1/organizations/{}'.format(test_organization.get('id')),
            {
                "name": self.test_organization_short_name + "1",
                "description": "daocloud1"
            })
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_organization2, 'name', self.test_organization_short_name + "1")
        self.assertxDictContainsEqual(test_organization2, 'description', 'daocloud1')
        status, data = self.delete('/v1/organizations/{}?force=true'.format(test_organization2.get('id')))
        self.assertEqual(status, 200)


class TestOrganizationUsers(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_organization_id = self.recreate_organization("testorguser").get("id")
        # create test user
        with sqlalchemy_session() as session:
            session.query(User).filter(User.username == "test_organization_user1").delete()
            session.query(User).filter(User.username == "test_organization_user2").delete()
        status, self.test_user_1 = self.post('/v1/users',
                                             {
                                                 "username": "test_organization_user1",
                                                 "email": "test_user_1@daocloud.io",
                                                 "phone_number": "18900001111",
                                                 "password": "test_user_1",
                                                 "role": "platform_member"
                                             })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_user_1, 'username', "test_organization_user1")
        status, self.test_user_2 = self.post('/v1/users',
                                             {
                                                 "username": "test_organization_user2",
                                                 "email": "test_organization_user2@daocloud.io",
                                                 "phone_number": "18900001112",
                                                 "password": "test_user_1",
                                                 "role": "platform_member"
                                             })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_user_2, 'username', "test_organization_user2")

    def testOrganizationUsers(self):
        status, test_organization_user = self.patch(
            '/v1/organizations/{}/users/{}'.format(self.test_organization_id, self.test_user_1.get('id')),
            {"organization_role": "organization_member"})
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_organization_user, 'organization_role', 'organization_member')

        status, test_organization_user = self.patch(
            '/v1/organizations/{}/users/{}'.format(self.test_organization_id, self.test_user_1.get('id')),
            {"organization_role": "organization_admin"})
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_organization_user, 'organization_role', 'organization_admin')

        status, test_organization_user = self.delete(
            '/v1/organizations/{}/users/{}'.format(self.test_organization_id, self.test_user_1.get('id')))
        self.assertEqual(status, 200)

        status, test_organization_user = self.get(
            '/v1/organizations/{}/users'.format(self.test_organization_id))
        self.assertEqual(status, 200)
        self.assertxDictNotContainsEqual(test_organization_user, 'id', self.test_user_1.get('id'))


class TestOrganizationQuotaGroup(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_organization_id = self.recreate_organization("testorgquota").get("id")


