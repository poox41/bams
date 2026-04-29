#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: long fei
@time: 18/12.14 下午7:02
"""

import logging

from app.projects.models import ProjectModel
from app.space.models import Space
from app.storage.database import sqlalchemy_session
from app.unit_tests.common import BaseTestCase
from app.projects.schema import ProjectSchema
import time

LOG = logging.getLogger(__name__)


class TestProject(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_space_id = "96bd1bdb-38cf-4fbd-9a1e-27f3c215da88"
        self.testproject_name = "test0"

        with sqlalchemy_session() as session:
            project = session.query(ProjectModel).filter(ProjectModel.name == self.testproject_name,
                                                         ProjectModel.space_id == self.test_space_id).first()
            if project:
                project.delete()
                session.add(project)

    def testproject(self):
        # post
        status, test_project_test1 = self.post('/v1/spaces/{}/projects'.format(self.test_space_id),
                                               {
                                                   "name": self.testproject_name,
                                                   "description": "test-test0"

                                               })
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_project_test1, "name", self.testproject_name)
        time.sleep(3)

        # get
        status, result = self.get(
            '/v1/spaces/{}/projects/{}'.format(self.test_space_id, test_project_test1.get("id")),
            check_status=False)
        self.assertEqual(status, 200)
        time.sleep(3)

        # get
        status, result = self.get(
            '/v1/spaces/{}/projects'.format(self.test_space_id), check_status=False)
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(result, "space_id", self.test_space_id)

        # patch
        status, test_project_test = self.patch(
            '/v1/spaces/{}/projects/{}'.format(self.test_space_id, test_project_test1.get("id")),
            {
                "description": "test-test2",
                "name": "test"

            })
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_project_test, "description", "test-test2")

        status, result = self.get(
            '/v1/spaces/{}/projects/{}'.format(self.test_space_id, test_project_test1.get("id")),
            check_status=False)
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(result, "space_id", self.test_space_id)

        # delete
        status, result = self.delete(
            '/v1/spaces/{}/projects/{}'.format(self.test_space_id, test_project_test1.get("id")))
        self.assertEqual(status, 200)
