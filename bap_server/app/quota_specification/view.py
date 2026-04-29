#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/2/8 13:38
"""
from flask import request

from app.auth.auth import require_platform_admin
from app.quota_specification.schema import QuotaSpecSchema
from app.quota_specification.service import add_quota_spec, update_quota_spec, delete_quota_spec, list_quota_spec, \
    get_quota_spec, list_all_quota_spec


def add_quota_spec_view():
    """创建配额规格"""
    require_platform_admin()
    spec_schema = QuotaSpecSchema(
        only=(
            'name',
            'cpu',
            'gpu',
            'memory',
            'desc'
        )
    ).load(request.get_json()).data
    return add_quota_spec(spec_schema)


def update_quota_spec_view():
    """修改配额规格"""
    require_platform_admin()
    spec_schema = QuotaSpecSchema(
        only=(
            'id',
            'name',
            'cpu',
            'gpu',
            'memory',
            'desc'
        )
    ).load(request.get_json()).data
    return update_quota_spec(spec_schema)


def delete_quota_spec_view(spec_id):
    """删除配额规格"""
    require_platform_admin()
    return delete_quota_spec(spec_id)


def list_quota_spec_view():
    """配额规格列表"""
    name = request.args.get('name')
    return list_quota_spec(name, True)


def quota_spec_detail_view(spec_id):
    """配额规格详情"""
    return get_quota_spec(spec_id)


def list_all_quota_spec_view():
    """配额规格"""
    name = request.args.get('name')
    return list_all_quota_spec(name)
