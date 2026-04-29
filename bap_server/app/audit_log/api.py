#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/2 16:23
"""
from flask import Blueprint

from app.audit_log.schema import AuditLogSchema
from app.audit_log.view import list_audit_log_view
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

audit_log_management = Blueprint("audit_log_management", __name__)


audit_log_management.add_url_rule(
    rule="/v1/spaces/<space_id>/audit_log",
    endpoint="list_audit_log",
    view_func=ViewFuncWarpper(
        list_audit_log_view,
        description=u"审计日志列表",
        query=AuditLogSchema,
        query_opts={
            "only": ('request_method', 'detail', 'username', 'begin_time', 'end_time')
        },
        responses={
            "200": {"schema": paginate_schema(AuditLogSchema),
                    "description": u"审计日志列表"}
        },
        tags=["audit_log", ],
        check_perm={"router_name": "AuditLog", "access_code": "auditLog.query"},
    ),
    methods=["GET"]
)
