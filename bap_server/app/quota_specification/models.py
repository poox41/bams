#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/2/8 13:37
"""
from uuid import uuid4

from sqlalchemy import Column, String, BigInteger

from app.models.base import Base

from sqlalchemy.dialects.mysql import DOUBLE


class QuotaSpecification(Base):
    __tablename__ = 't_cms_quota_specification'
    id = Column(BigInteger, primary_key=True, autoincrement=True, default=0)

    name = Column(String(255), default='', nullable=False, comment='配额规格名称')

    cpu = Column(DOUBLE, nullable=False, comment='cpu')

    memory = Column(DOUBLE, nullable=False, comment='memory')

    gpu = Column(DOUBLE, nullable=False, comment='gpu')

    desc = Column(String(255), default='', nullable=False, comment='描述')
