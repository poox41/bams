#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/8/14 上午9:31
"""
from app.utils.api_exception import BadRequestException
from flask_babel import Babel, lazy_gettext as gettext
import requests
import logging
import json
from flask_babel import Babel, lazy_gettext as gettext
from app.utils.api_exception import InternalServerError
from app.user.user_storage_provider.client import UserStorageProviderClient
from app.config.common import config
import time

LOG = logging.getLogger(__name__)


class KeyCloakClient(UserStorageProviderClient):
    type = 'keycloak'

    def __init__(self, api, client_id, client_secret, mapper=None, params=None, group_top=''):
        '''

        :param api: like:{{KEYCLOCK_BASE_URL}}/auth/realms/{{realm_name}}
        :param client_id:
        :param client_secret:
        :param mapper: {"user":{"user_field":"keycloak_field"},"group":{}}
        :param realm_name:
        '''
        if api and api[-1] == '/':
            api = api[:-1]
        self.token_api = api
        self.api = self.token_api.replace("/auth/realms/", "/auth/admin/realms/")
        self.group_top = group_top
        self.realm_name = self.token_api[self.token_api.rfind('/') + 1:]

        if not mapper:
            mapper = {
                "user": {
                    "username": "username",
                    "email": "email",
                    "enabled": "enabled",
                    "created_at": "createdTimestamp",

                    "phone_number": "attributes.phone_number",
                    "company_name": "attributes.company_name",
                    "platform_role": "attributes.platform_role",
                    "locale": "attributes.locale",
                    "timezone": "attributes.timezone",
                }, "group": {
                    "name": "name",
                    "subGroups": "subGroups",
                }
            }
        self._to_user_mapper = mapper.get('user', {})
        self._to_keycloak_user_mapper = {v: k for k, v in mapper.get('user', {}).items()}

        self._to_group_mapper = mapper.get('group', {})
        self._to_keycloak_group_mapper = {v: k for k, v in mapper.get('group', {}).items()}

        self.client_id = client_id
        self.client_secret = client_secret
        self._token = None

    def _get_json(self, respose):
        try:
            LOG.debug("call keycloak %s %s result: %s %s", respose.request.method, respose.url, respose.status_code,
                      respose.text)
            return respose.json()
        except:
            LOG.error("call keycloak %s %s error: %s %s", respose.request.method, respose.url, respose.status_code,
                      respose.text)
        return {}

    def token(self):
        if not self._token or time.time() - self._token_refresh_time > self._token_expires_in:
            data = {
                "client_id": "security-admin-console",
                "username": self.client_id,
                "password": self.client_secret,
                "grant_type": "password"
            }
            result = self._get_json(requests.post('{}/protocol/openid-connect/token'.format(self.token_api), data=data))
            if result.get("access_token"):
                self._token = result.get("access_token")
                self._token_expires_in = int(result.get("expires_in", 0)) - 20
                self._token_refresh_time = time.time()
        return self._token

    @property
    def auth(self):
        class KeyCloakAuth(requests.auth.AuthBase):
            def __init__(self, keyCloakClient):
                self.keyCloakClient = keyCloakClient

            def __call__(self, r):
                r.headers['Authorization'] = 'bearer {}'.format(self.keyCloakClient.token())
                return r

        return KeyCloakAuth(self)

    def valid(self, need_raise=True):
        if need_raise and not self.token():
            raise BadRequestException(gettext('config error,can not login to keycloak {}').format(self.api))
        return True if self.token() else False

    def get_generator_groups(self, search=None):
        page_start = 0
        page_num = 100
        groups = self.get_groups(search, page_start, page_num)
        while groups:
            for group in groups:
                yield group
            page_start += page_num
            groups = self.get_groups(search, page_start, page_num)

    def get_groups(self, search=None, page_start=None, page_num=None,
                   return_keycloak_group=False):
        params = {'search': search, 'first': page_start, 'max': page_num}
        groups = []
        keycloak_groups = self._get_json(requests.get('{}/groups'.format(self.api), auth=self.auth, params=params))
        if not keycloak_groups:
            # fixme zzg: 不知道为什么，第一次搜索就是空
            keycloak_groups = self._get_json(requests.get('{}/groups'.format(self.api), auth=self.auth, params=params))

        if return_keycloak_group:
            return keycloak_groups
        for keycloak_group in keycloak_groups:
            groups.append(self.to_group(keycloak_group))
        return groups

    def get_groups_of_user(self, username, return_keycloak_group=False):
        existed_user = self.get_users(username=username, page_num=1, return_keycloak_user=True)
        groups = []
        keycloak_groups = self._get_json(
            requests.get('{}/users/{}/groups'.format(self.api, existed_user[0].get('id')), auth=self.auth))
        if return_keycloak_group:
            return keycloak_groups
        for keycloak_group in keycloak_groups:
            groups.append(self.to_group(keycloak_group))
        return groups

    def create_or_update_group(self, group):
        keycloak_group = self.to_keycloak_group(group)
        # fixme :add gidnumber for keycloak sync group to ldap with objectclass=posixgroup
        if config.KEYCLOACK_GROUP_ADD_GIDNUMBER and not keycloak_group['attributes'].get('gidNumber'):
            keycloak_group['attributes']['gidNumber'] = ["10000"]

        existed_group = self.get_groups(search=keycloak_group.get('name'), page_num=1, return_keycloak_group=True)

        if existed_group:
            respose = requests.put('{}/groups/{}'.format(self.api, existed_group[0].get('id')), auth=self.auth,
                                   json=keycloak_group)
            if respose.status_code != 204:
                LOG.debug("update_or_create_user error %s %s", respose.status_code, respose.content)
                raise BadRequestException(gettext('update user to keyCloak fail'))
        else:
            respose = requests.post('{}/groups'.format(self.api), auth=self.auth, json=keycloak_group)
            if respose.status_code != 201:
                LOG.debug("create_or_update_group error %s %s", respose.status_code, respose.content)
                raise BadRequestException(gettext('update group to keyCloak fail'))
        return self.to_group(keycloak_group)

    def get_generator_users(self, username=None, email=None, search=None):
        page_start = 0
        page_num = 100
        users = self.get_users(username, email, search, page_start, page_num)
        while users:
            for user in users:
                yield user
            page_start += page_num
            users = self.get_users(username, email, search, page_start, page_num)

    def get_users(self, username=None, email=None, search=None, page_start=None, page_num=None,
                  return_keycloak_user=False):
        '''

        :return: users
        '''
        params = {'username': username, 'email': email, 'search': search, 'first': page_start, 'max': page_num}
        users = []
        keycloak_users = self._get_json(requests.get('{}/users'.format(self.api), auth=self.auth, params=params))
        if not keycloak_users:
            # fixme zzg: 不知道为什么，第一次搜索就是空
            keycloak_users = self._get_json(requests.get('{}/users'.format(self.api), auth=self.auth, params=params))

        if return_keycloak_user:
            return keycloak_users
        for keycloak_user in keycloak_users:
            users.append(self.to_user(keycloak_user))
        return users

    def update_or_create_user_group(self, user, groups=None):
        keycloak_user = self.to_keycloak_user(user)
        existed_user = self.get_users(username=keycloak_user.get('username'), page_num=1,
                                      return_keycloak_user=True)
        if not existed_user:
            raise BadRequestException(
                gettext('update keyCloak user fail,can not find user {}').format(keycloak_user.get('username')))
        for group_name in groups:
            existed_group = self.get_groups(search=group_name, page_num=1,
                                            return_keycloak_group=True)
            if not existed_group:
                raise BadRequestException(gettext('update keyCloak user fail,can not find group {}').format(group_name))
            respose = requests.put(
                '{}/users/{}/groups/{}'.format(self.api, existed_user[0].get('id'), existed_group[0].get('id')),
                auth=self.auth,
                json={"realm": self.realm_name, "userId": existed_user[0].get('id'),
                      "groupId": existed_group[0].get('id')})
            if respose.status_code != 204:
                # fixme zzg: 不知道为什么，第一次更新会500
                respose = requests.put(
                    '{}/users/{}/groups/{}'.format(self.api, existed_user[0].get('id'), existed_group[0].get('id')),
                    auth=self.auth,
                    json={"realm": self.realm_name, "userId": existed_user[0].get('id'),
                          "groupId": existed_group[0].get('id')})
            if respose.status_code != 204:
                LOG.debug("update_or_create_user_group error %s %s", respose.status_code, respose.content)
                raise BadRequestException(
                    gettext('update keyCloak user {} to group {}  fail').format(keycloak_user.get('username'),
                                                                                group_name))

    def update_or_create_user(self, user, groups=None):
        keycloak_user = self.to_keycloak_user(user)
        if not keycloak_user.get('firstName'):
            keycloak_user['firstName'] = keycloak_user.get('username')
        if not keycloak_user.get('lastName'):
            keycloak_user['lastName'] = keycloak_user.get('username')
        if groups:
            keycloak_user['groups'] = groups
        existed_user = self.get_users(username=keycloak_user.get('username'), page_num=1, return_keycloak_user=True)

        if existed_user:
            respose = requests.put('{}/users/{}'.format(self.api, existed_user[0].get('id')), auth=self.auth,
                                   json=keycloak_user)
            if respose.status_code != 204:
                LOG.debug("update_or_create_user error %s %s", respose.status_code, respose.content)
                raise BadRequestException(gettext('update user to keyCloak fail'))
            result = keycloak_user
        else:
            respose = requests.post('{}/users'.format(self.api), auth=self.auth, json=keycloak_user)
            if respose.status_code not in (200, 201):
                LOG.debug("update_or_create_user error %s %s", respose.status_code, respose.content)
                raise BadRequestException(gettext('update user to keyCloak fail'))
            result = keycloak_user
        return self.to_user(result)

    def update_user_password(self, username, password):
        existed_user = self.get_users(username=username, page_num=1, return_keycloak_user=True)
        if not existed_user:
            raise BadRequestException(gettext('update user to keyCloak fail'))
        existed_user = existed_user[0]
        respose = requests.put('{}/users/{}/reset-password'.format(self.api, existed_user.get('id')), auth=self.auth,
                               json={"type": "password", "temporary": False, "value": password})
        if respose.status_code != 204:
            raise BadRequestException(gettext('update user to keyCloak fail'))
        return existed_user

    def check_user_password(self, username, password):
        data = {
            "client_id": "security-admin-console",
            "username": username,
            "password": password,
            "grant_type": "password"
        }
        result = self._get_json(requests.post('{}/protocol/openid-connect/token'.format(self.token_api), data=data))
        return True if 'access_token' in result else False

    def to_keycloak_group(self, group):
        keycloak_group = {"attributes": {}}
        for k, v in self._to_keycloak_group_mapper.items():
            if group.get(v):
                if k.startswith("attributes."):
                    keycloak_group['attributes'][k[len("attributes."):]] = group.get(v)
                else:
                    keycloak_group[k] = group.get(v)

        return keycloak_group

    def to_group(self, keycloak_group):
        group = {}
        for k, v in self._to_group_mapper.items():
            group[k] = keycloak_group.get(v, keycloak_group.get('attributes', {}).get(v, [''])[0])
        return group

    def to_keycloak_user(self, user):
        keycloak_user = {"attributes": {}}
        for k, v in self._to_keycloak_user_mapper.items():
            if k.startswith("attributes."):
                keycloak_user['attributes'][k[len("attributes."):]] = [user.get(v)]
            else:
                keycloak_user[k] = user.get(v)

        return keycloak_user

    def to_user(self, keycloak_user):
        user = {}
        for k, v in self._to_user_mapper.items():
            if keycloak_user.get(v, keycloak_user.get('attributes', {}).get(v)):
                user[k] = keycloak_user.get(v, keycloak_user.get('attributes', {}).get(v))
        return user
