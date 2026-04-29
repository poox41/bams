#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/14 下午12:18
"""

import json
import logging
from unittest import TestCase

from flask_babel import lazy_gettext as gettext

from app.app_runner import create_app as _create_app
from app.space.models import Space
from app.storage.database import db, sqlalchemy_session
from app.zone.models import AvailableZone

LOG = logging.getLogger(__name__)

from app.config.common import config
from app.organization.models import Organization


class BaseTestCase(TestCase):
    def get_before_run_test_app(self):
        if not hasattr(self, "app") or not self.app:
            self.app = _create_app()
        return self.app

    def recreate_organization(self, organizatio_name):
        with sqlalchemy_session() as session:
            session.query(Organization).filter(Organization.short_name == organizatio_name).delete()
            session.query(Space).filter(Space.short_name == organizatio_name).delete()
        status, test_organization = self.post(
            "/v1/organizations",
            {"name": organizatio_name, "description": organizatio_name, "short_name": organizatio_name},
        )
        self.assertEqual(status, 201)
        self.test_organization_id = test_organization.get("id")
        return test_organization

    def create_test_app(self):
        config.get_config("TEST")
        LOG.info("database use:%s", config.DATABASE_URL)
        if "test" not in config.DATABASE_URL:
            LOG.error("please use a db name like 'test_xxx' ,because the testcase will clean the database")
            raise Exception(gettext("database name error"))
        # if database_exists(config.DATABASE_URL):
        #     drop_database(config.DATABASE_URL)
        #     create_database(config.DATABASE_URL)
        self.get_before_run_test_app()
        self.app.config["JSONIFY_PRETTYPRINT_REGULAR"] = False
        self.app_client = self.app.test_client()
        self.db = db
        self.headers = {
            "content_type": "application/json",
            "authorization": "Bearer {}".format(self.get_test_admin_user_client()),
        }
        self.set_user_locate()
        self.create_test_data()

    def create_test_data(self):
        from app.user.models import User

        # create test organization,space
        self.test_zone_id = None
        with sqlalchemy_session() as session:
            self.test_zone_id = session.query(AvailableZone).first().id
            space = session.query(Space).filter(Space.short_name == "admindefault").first()
            self.test_space_id = space.id
            self.test_organization_id = space.organization_id

        LOG.info("init app finish:%s", config.DATABASE_URL)
        # create test user
        with sqlalchemy_session() as session:
            session.query(User).filter(User.username == "test_common_member_user").delete()
            session.query(User).filter(User.username == "test_common_admin_user").delete()
        status, self.test_common_member_user = self.post(
            "/v1/users",
            {
                "username": "test_common_member_user",
                "email": "test_common_member_user@daocloud.io",
                "phone_number": "1891001113",
                "password": "test_common_member_user",
                "role": "platform_member",
            },
        )
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_common_member_user, "username", "test_common_member_user")
        status, self.test_common_admin_user = self.post(
            "/v1/users",
            {
                "username": "test_common_admin_user",
                "email": "test_common_admin_user@daocloud.io",
                "phone_number": "18910001114",
                "password": "test_common_admin_user",
                "role": "platform_admin",
            },
        )
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(self.test_common_admin_user, "username", "test_common_admin_user")

    def _assertxDictContainsEqual(self, dict_data, check_key, check_value=None):
        if type(dict_data) == list:
            if len(dict_data) > 0 and type(dict_data[0]) == dict:
                for list_data in dict_data:
                    if self._assertxDictContainsEqual(list_data, check_key, check_value):
                        return True
                return False
            else:
                return False
        for key, value in dict_data.items():
            if key == check_key:
                if check_value is None or value == check_value:
                    return True
            elif type(value) == list or type(value) == dict:
                if self._assertxDictContainsEqual(value, check_key, check_value):
                    return True
        return False

    def assertxDictContainsEqual(self, dict_data, check_key, check_value=None):
        if not self._assertxDictContainsEqual(dict_data, check_key, check_value):
            raise self.failureException(gettext("{}:{} not in dict_data {}".format(check_key, check_value, dict_data)))

    def assertxDictNotContainsEqual(self, dict_data, check_key, check_value=None):
        if self._assertxDictContainsEqual(dict_data, check_key, check_value):
            raise self.failureException(gettext("{}:{} in dict_data {}".format(check_key, check_value, dict_data)))

    def set_user_locate(self, locale="en"):
        status, result = self.patch("/v1/user/info", {"locale": locale})
        LOG.info("set_user_locate :%s", result)

    def login(self, username, password):
        rv = self.app_client.post(
            "/v1/login",
            data=json.dumps({"username": username, "password": password}),
            follow_redirects=True,
            content_type="application/json",
        )
        token = json.loads(rv.data)["token"]
        LOG.info("get user token %s", token)
        return json.loads(rv.data)["token"]

    def get(self, url, data=None, headers=None, check_status=True, query_string=None):
        result_headers = {}
        if not headers:
            headers = {}
        result_headers.update(self.headers)
        result_headers.update(headers)
        rv = self.app_client.get(url, data=data, headers=result_headers, query_string=query_string)
        # LOG.info("get user info %s", json.loads(rv.data))
        if rv.status_code != 404 and rv.status_code >= 400:
            LOG.error("request error %s", json.loads(rv.data))
            if check_status:
                raise self.failureException(gettext("http error: {}".format(rv.data)))
        return rv.status_code, json.loads(rv.data)

    def post(self, url, data=None, headers=None, check_status=True):
        result_headers = {}
        if not headers:
            headers = {}
        result_headers.update(self.headers)
        result_headers.update(headers)
        if data:
            data = json.dumps(data)
        else:
            data = {}
        rv = self.app_client.post(
            url, data=data, follow_redirects=True, content_type="application/json", headers=result_headers
        )
        # LOG.info("get user info %s", json.loads(rv.data))
        if rv.status_code >= 400:
            LOG.error("request error %s", json.loads(rv.data))
            if check_status:
                raise self.failureException(gettext("http error: {}".format(rv.data)))
        return rv.status_code, json.loads(rv.data)

    def patch(self, url, data=None, headers=None, check_status=True):
        result_headers = {}
        if not headers:
            headers = {}
        result_headers.update(self.headers)
        result_headers.update(headers)
        rv = self.app_client.patch(
            url, data=json.dumps(data), follow_redirects=True, content_type="application/json", headers=result_headers
        )
        if rv.status_code != 404 and rv.status_code >= 400:
            LOG.error("request error %s", json.loads(rv.data))
            if check_status:
                raise self.failureException(gettext("http error: {}".format(rv.data)))
        return rv.status_code, json.loads(rv.data)

    def put(self, url, data=None, headers=None, check_status=True):
        result_headers = {}
        if not headers:
            headers = {}
        result_headers.update(self.headers)
        result_headers.update(headers)
        rv = self.app_client.put(
            url, data=json.dumps(data), follow_redirects=True, content_type="application/json", headers=result_headers
        )
        # LOG.info("get user info %s", json.loads(rv.data))
        if rv.status_code != 404 and rv.status_code >= 400:
            LOG.error("request error %s", json.loads(rv.data))
            if check_status:
                raise self.failureException(gettext("http error: {}".format(rv.data)))
        return rv.status_code, json.loads(rv.data)

    def delete(self, url, headers=None, check_status=True):
        result_headers = {}
        if not headers:
            headers = {}
        result_headers.update(self.headers)
        result_headers.update(headers)
        rv = self.app_client.delete(url, follow_redirects=True, content_type="application/json", headers=result_headers)
        # LOG.info("get user info %s", json.loads(rv.data))
        json_data = None
        if rv.status_code != 404 and rv.status_code >= 400:
            LOG.error("request error %s", json.loads(rv.data))
            if check_status:
                raise self.failureException(gettext("http error: {}".format(rv.data)))
        if rv.data:
            json_data = json.loads(rv.data)
        return rv.status_code, json_data

    def get_test_admin_user_client(self):
        return self.login("admin", "admin")

    def get_test_organization_user(self):
        # TODO
        pass

    def get_test_space_user(self):
        # TODO
        pass
