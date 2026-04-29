#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2018/7/22 下午1:54
# @Author  : Vassago
# @File    : test_zone.py
# @Software: PyCharm

from app.storage.database import sqlalchemy_session
from app.unit_tests.common import BaseTestCase
from app.zone.models import AvailableZone


class ZoneTestCase(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.test_zone_name = "test-zone"
        self.test_zone_area = "test"
        self.test_zone_env = "zone"
        with sqlalchemy_session() as session:
            session.query(AvailableZone).filter(AvailableZone.name == self.test_zone_name).delete()
            session.query(AvailableZone).filter(AvailableZone.name == 'testupzoneup').delete()

    def test_update_platform_zone(self):
        data = [
            {"name": self.test_zone_name, "area": {"name": self.test_zone_area}, "env": {"name": self.test_zone_env},
             "available": False, "is_prod": False}]
        status, result = self.post("/v1/zones", data)
        self.assertEqual(status, 200)
        self.test_result = result

        status, result = self.get("/v1/zones")
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(result, 'name', self.test_zone_name)

        up_zone = self.test_result[0]
        up_zone["area"]["name"] = self.test_zone_area + 'up'
        up_zone["env"]["name"] = self.test_zone_env + 'up'
        up_zone["name"] = up_zone["area"]["name"] + up_zone["env"]["name"]

        status, data = self.put("/v1/zones", self.test_result)
        self.assertEqual(status, 200)

        status, result = self.delete("/v1/zone/{}".format(up_zone['id']))

        self.assertEqual(status, 200)
