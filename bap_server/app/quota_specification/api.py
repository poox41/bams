#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/2/8 13:37
"""
from flask import Blueprint

from app.quota_specification.schema import QuotaSpecSchema
from app.quota_specification.view import add_quota_spec_view, update_quota_spec_view, delete_quota_spec_view, \
    list_quota_spec_view, quota_spec_detail_view, list_all_quota_spec_view
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

quota_spec_management = Blueprint("quota_spec_management", __name__)

QUOTA_SPEC_API = "/v1/quota/spec"

quota_spec_management.add_url_rule(
    rule=QUOTA_SPEC_API,
    endpoint="add_quota_spec",
    view_func=ViewFuncWarpper(
        add_quota_spec_view,
        description=u"新增配额规格",
        body=QuotaSpecSchema,
        body_opts={
            "only": ('name', 'cpu', 'gpu', 'memory', 'desc'),
            "partial": ('name', 'cpu', 'gpu', 'memory', 'desc')
        },
        responses={
            "200": {"schema": QuotaSpecSchema,
                    "description": u"新增配额规格"}
        },
        tags=["quota_spec", ]
    ),
    methods=["POST"]
)

quota_spec_management.add_url_rule(
    rule=QUOTA_SPEC_API,
    endpoint="update_quota_spec",
    view_func=ViewFuncWarpper(
        update_quota_spec_view,
        description=u"修改配额规格",
        body=QuotaSpecSchema,
        body_opts={
            "only": ('id', 'name', 'cpu', 'gpu', 'memory', 'desc'),
            "partial": ('id', 'name', 'cpu', 'gpu', 'memory', 'desc')
        },
        responses={
            "200": {"schema": QuotaSpecSchema,
                    "description": u"修改配额规格成功"}
        },
        tags=["quota_spec", ]
    ),
    methods=["PUT"]
)

quota_spec_management.add_url_rule(
    rule=QUOTA_SPEC_API + "/<spec_id>",
    endpoint="delete_quota_spec",
    view_func=ViewFuncWarpper(
        delete_quota_spec_view,
        description=u"删除配额规格",
        responses={
            "200": {"description": u"删除配额规格成功"}
        },
        tags=["quota_spec", ]
    ),
    methods=["DELETE"]
)

quota_spec_management.add_url_rule(
    rule=QUOTA_SPEC_API,
    endpoint="list_quota_spec",
    view_func=ViewFuncWarpper(
        list_quota_spec_view,
        description=u"配额规格列表",
        query=QuotaSpecSchema,
        query_opts={
            "only": 'name'
        },
        responses={
            "200": {"schema": paginate_schema(QuotaSpecSchema),
                    "opts": {"many": True},
                    "description": u"获取配额规格列表"},
            "404": {"schema": APIException, "description": u"获取配额规格列表失败"}
        },
        tags=["quota_spec", ]
    ),
    methods=["GET"]
)


quota_spec_management.add_url_rule(
    rule=QUOTA_SPEC_API + '/<spec_id>',
    endpoint="get_quota_spec",
    view_func=ViewFuncWarpper(
        quota_spec_detail_view,
        description=u"配额规格详情",
        responses={
            "200": {"schema": QuotaSpecSchema,
                    "description": u"获取配额规格详情"},
            "404": {"schema": APIException, "description": u"获取配额规格详情失败"}
        },
        tags=["quota_spec", ]
    ),
    methods=["GET"]
)

quota_spec_management.add_url_rule(
    rule=QUOTA_SPEC_API + '/all',
    endpoint="list_all_quota_spec",
    view_func=ViewFuncWarpper(
        list_all_quota_spec_view,
        description=u"所有配额规格",
        query=QuotaSpecSchema,
        query_opts={
            "only": 'name'
        },
        responses={
            "200": {"schema": QuotaSpecSchema,
                    "opts": {"many": True},
                    "description": u"所有配额规格"},
            "404": {"schema": APIException, "description": u"所有配额规格"}
        },
        tags=["quota_spec", ]
    ),
    methods=["GET"]
)
