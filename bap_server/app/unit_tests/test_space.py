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


class TestSpace(BaseTestCase):
    def setUp(self):
        self.create_test_app()

    def testgetAll(self):
        status, data = self.get('/v1/spaces')
        assert 'name' in data[0]


class TestSpace(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_space_short_name = "testspace"
        with sqlalchemy_session() as session:
            session.query(Space).filter(Space.short_name == self.test_space_short_name).delete()

    def testSpace(self):
        status, test_space = self.post('/v1/spaces',
                                       {
                                           "name": self.test_space_short_name,
                                           "description": "daocloud",
                                           "organization_id": self.test_organization_id,
                                           "short_name": self.test_space_short_name
                                       })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_space, 'short_name', self.test_space_short_name)

        status, test_space2 = self.patch(
            '/v1/spaces/{}'.format(test_space.get('id')),
            {
                "name": "daocloud1",
                "description": "daocloud1"
            })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_space2, 'name', 'daocloud1')
        self.assertxDictContainsEqual(test_space2, 'description', 'daocloud1')

        status, data = self.delete('/v1/spaces/{}'.format(test_space2.get('id')))
        self.assertEqual(status, 200)


class TestSpaceUsers(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_space_short_name = "testspaceusers"
        with sqlalchemy_session() as session:
            session.query(Space).filter(Space.short_name == self.test_space_short_name).delete()
        status, self.test_space = self.post('/v1/spaces',
                                            {
                                                "name": self.test_space_short_name,
                                                "description": "daocloud",
                                                "organization_id": self.test_organization_id,
                                                "short_name": self.test_space_short_name
                                            })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_space, 'short_name', self.test_space_short_name)

        # create test user
        with sqlalchemy_session() as session:
            session.query(User).filter(User.username == "test_space_user1").delete()
            session.query(User).filter(User.username == "test_space_user2").delete()
        status, self.test_user_1 = self.post('/v1/users',
                                             {
                                                 "username": "test_space_user1",
                                                 "email": "test_space_user1@daocloud.io",
                                                 "phone_number": "18900001113",
                                                 "password": "test_space_user1",
                                                 "role": "platform_member"
                                             })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_user_1, 'username', "test_space_user1")
        status, self.test_user_2 = self.post('/v1/users',
                                             {
                                                 "username": "test_space_user2",
                                                 "email": "test_space_user2@daocloud.io",
                                                 "phone_number": "18900001114",
                                                 "password": "test_space_user2",
                                                 "role": "platform_member"
                                             })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_user_2, 'username', "test_space_user2")

    def testSpaceUsers(self):
        status, test_space_user = self.patch(
            '/v1/spaces/{}/users/{}'.format(self.test_space.get('id'), self.test_user_1.get('id')),
            {"space_role": "space_member"})
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_space_user, 'space_role', 'space_member')
        status, test_space_user = self.patch(
            '/v1/spaces/{}/users/{}'.format(self.test_space.get('id'), self.test_user_1.get('id')),
            {"space_role": "space_admin"})
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_space_user, 'space_role', 'space_admin')
        status, test_space_user = self.delete(
            '/v1/spaces/{}/users/{}'.format(self.test_space.get('id'), self.test_user_1.get('id')))
        self.assertEqual(status, 200)
        status, test_space_user = self.get(
            '/v1/spaces/{}/users'.format(self.test_space.get('id')))
        self.assertEqual(status, 200)
        self.assertxDictNotContainsEqual(test_space_user, 'id', self.test_user_1.get('id'))


class TestSpaceQuotaGroup(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_space_short_name = "testspacequota"
        self.test_organization_id = self.recreate_organization(self.test_space_short_name).get("id")

        with sqlalchemy_session() as session:
            session.query(Space).filter(Space.short_name == self.test_space_short_name).delete()
        status, self.test_space = self.post('/v1/spaces',
                                            {
                                                "name": self.test_space_short_name,
                                                "description": "daocloud",
                                                "organization_id": self.test_organization_id,
                                                "short_name": self.test_space_short_name
                                            })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_space, 'short_name', self.test_space_short_name)
        self.test_space_id = self.test_space.get("id")

        status, test_organization_quota_group = self.patch(
            '/v1/organizations/{}/organization_quota_groups'.format(self.test_organization_id),
            [{
                "quota_group_id": self.test_quota_group.get("id")
            }])
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_organization_quota_group, 'quota_group_id', self.test_quota_group.get("id"))

        self.test_quota_group = None
        self.test_quota_group_big = None

        _, test_quota_groups = self.get('/v1/quota_groups')
        for quota_group in test_quota_groups:
            if quota_group.get('name') == "test_quota_group":
                self.test_quota_group = quota_group
            elif quota_group.get('name') == "test_quota_group2":
                self.test_quota_group2 = quota_group
            elif quota_group.get('name') == "test_quota_group_big":
                self.test_quota_group_big = quota_group

        if not self.test_quota_group:
            _, self.test_quota_group = self.post('/v1/organizations/{}/quota_groups'.format(self.test_organization_id),
                                                 {
                                                     "name": "test_quota_group",
                                                     "description": "description",
                                                     "quota_group_limits": [
                                                         {"quota_field_id": self.test_quota_filed.get("id"),
                                                          "limit": 2
                                                          }
                                                     ]
                                                 })
        assert self.test_quota_group.get("name") == "test_quota_group"

        if not self.test_quota_group_big:
            _, self.test_quota_group_big = self.post(
                '/v1/organizations/{}/quota_groups'.format(self.test_organization_id),
                {
                    "name": "test_quota_group_big",
                    "description": "description",
                    "quota_group_limits": [
                        {"quota_field_id": self.test_quota_filed.get("id"),
                         "limit": 4
                         }
                    ]
                })
        assert self.test_quota_group_big.get("name") == "test_quota_group_big"



class TestSpaceApprovals(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_space_short_name = "testspaceapprovals"
        with sqlalchemy_session() as session:
            session.query(Space).filter(Space.short_name == self.test_space_short_name).delete()
        status, self.test_space = self.post('/v1/spaces',
                                            {
                                                "name": self.test_space_short_name,
                                                "description": "daocloud",
                                                "organization_id": self.test_organization_id,
                                                "short_name": self.test_space_short_name
                                            })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_space, 'short_name', self.test_space_short_name)
        self.test_space_id = self.test_space.get("id")
