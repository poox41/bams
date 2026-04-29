#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/8/16 下午3:17
"""


class UserStorageProviderClient():
    SYNC_TYPE_WRITABLE = 'writable'
    SYNC_TYPE_READONLY = 'read-only'

    type = 'Base'
    sync_type = ''
    auto_sync = ''
    auto_sync_period = ''

    def __init__(self, api, client_id, client_secret, mapper, params=None):
        pass

    def valid(self):
        pass

    def get_users(self, username=None, email=None, search=None):
        pass

    def update_or_create_user(self, user):
        pass

    def check_user_password(self, username, password):
        pass
