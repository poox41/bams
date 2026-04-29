#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/2 16:24
"""
import json

from flask import request, g

from app.audit_log.model import AuditLog
from app.audit_log.service import list_audit_log, save_audit_log
from app.utils.common import PaginationHandler


def list_audit_log_view(space_id, paginated=True):
    """
    function: 日志列表
    """
    request_method = request.args.get("request_method")
    detail = request.args.get("detail")
    username = request.args.get("username")
    begin_time = request.args.get("begin_time")
    end_time = request.args.get("end_time")
    order_type = request.args.get("order_type", "desc")
    query = list_audit_log(space_id, begin_time, detail, end_time, request_method, username, order_type)
    if paginated:
        data = PaginationHandler(query)
    else:
        data = query.all()
    return data
