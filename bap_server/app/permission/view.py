#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 22/1/18 下午12:15
"""
from app.auth.auth import check_permission
from app.permission.service import init_permission, permission_list


def init_permission_view():
    init_permission()


def permission_list_view():
    return permission_list()
