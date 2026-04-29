#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/2 16:24
"""
import json
import logging

from flask import request, g

from app.audit_log.model import AuditLog
from app.storage.database import sqlalchemy_session
LOG = logging.getLogger(__name__)


def list_audit_log(space_id, begin_time, detail, end_time, request_method, username, order_type="desc"):
    """
    function: 列出审计日志
    """
    with sqlalchemy_session() as session:
        query = session.query(AuditLog).filter(AuditLog.space_id == space_id)
        if request_method:
            query = query.filter(AuditLog.request_method == request_method)
        if detail:
            query = query.filter(AuditLog.detail.ilike("%{}%".format(detail.replace("%", "\%"))))
        if username:
            query = query.filter(AuditLog.username.ilike("%{}%".format(username.replace("%", "\%"))))
        if begin_time:
            query = query.filter(AuditLog.created_at.__ge__(begin_time))
        if end_time:
            query = query.filter(AuditLog.created_at.__le__(end_time))
        if order_type == "asc":
            query = query.order_by(AuditLog.created_at.asc())
        else:
            query = query.order_by(AuditLog.created_at.desc())
        return query


def init_audit_log(detail):
    """
    function: 保存日志
    params: detail:详情,
    """
    params = None
    if request.content_type and request.content_type.find('application/json') != -1:
        if request.get_json():
            params = request.get_json()
    else:
        params = request.args
    user = g.user
    space = g.space
    ip = request.headers['X-Real-IP'] if 'X-Real-IP' in request.headers else ''

    if not ip:
        ip = request.headers['X-Forwarded-For'] if 'X-Forwarded-For' in request.headers else request.remote_addr
    audit_log = AuditLog(
        detail=detail,
        request_ip=ip,
        request_path=request.path,
        request_method=request.method,
        request_params=params,
        space_id=space.id if space is not None else "",
        user_id=user.id if user is not None else "",
        username=user.username if user is not None else "",
    )
    g.audit_log = audit_log


def save_audit_log(audit_log: AuditLog):
    """
    function: 保存审计日志
    """
    with sqlalchemy_session() as session:
        session.add(audit_log)
        return audit_log
