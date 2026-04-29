#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 22/1/18 下午12:15
"""
from uuid import uuid4

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.models.base import Base


class Permission(Base):
    __tablename__ = 't_ucs_permission'

    id = Column(String(255), primary_key=True, default=lambda: str(uuid4()))

    name = Column(String(255), default='', nullable=False, comment='权限名')

    route_name = Column(String(255), default='', nullable=False, comment='路由名称')

    icon_class = Column(String(255), default='', nullable=False, comment='图标')

    access_code = Column(String(64), default='', nullable=False, comment='权限code')

    permission_type = Column(String(64), default='', nullable=False, comment='权限类型')

    parent_id = Column(String(255), default='0', nullable=False, comment='父级id')

    desc = Column(String(255), default='', nullable=False, comment='描述')
