#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/2 16:24
"""
from sqlalchemy import Column, BigInteger, String, JSON

from app.models.base import Base
from app.utils.enums import EnumType


class ResultEnum(EnumType):
    SUCCESS = ("SUCCESS", "成功")
    FAILED = ("FAILED", "失败")


class AuditLog(Base):
    __tablename__ = 't_bms_audit_log'
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    detail = Column(String(500), default='', nullable=False, comment='操作详情')
    request_path = Column(String(1000), default='', nullable=False, comment='请求path')
    request_params = Column(JSON, default={}, comment='请求参数')
    request_method = Column(String(50), default='', nullable=False, comment='请求方式')
    request_ip = Column(String(64), default='', nullable=False, comment='请求ip')
    space_id = Column(String(255), default='', nullable=False, comment='租户id')
    user_id = Column(String(255), default='', nullable=False, comment='用户id')
    username = Column(String(255), default='', nullable=False, comment='用户名')
    request_result = Column(String(50), default=ResultEnum.SUCCESS, comment="请求结果")
    failed_reason = Column(String(2000), default='', nullable=False, comment="失败原因")
