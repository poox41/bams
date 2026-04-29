#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/1/18 14:52
"""
from uuid import uuid4

from sqlalchemy import Column, String, Boolean, BigInteger, UniqueConstraint
from sqlalchemy.orm import relationship

from app.models.base import Base


class Role(Base):
    __tablename__ = 't_ucs_role'
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    role_name = Column(String(128, collation="utf8mb4_bin"), default='', nullable=False, comment='角色名')
    role_code = Column(String(128), default='', nullable=False, comment='角色CODE')
    is_available = Column(Boolean, default=True, nullable=False, comment='是否可用')
    mode = Column(String(16), default='readwrite', nullable=False, comment='扩展字段 文件系统权限:readonly/readwrite')
    UniqueConstraint(role_name, name='uk_role_name')


class RolePermission(Base):
    __tablename__ = 't_ucs_role_permission_rel'
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    role_id = Column(BigInteger, nullable=False, default=0, comment='角色id')
    permission_id = Column(String(255), nullable=False, default='', comment='权限id')
    UniqueConstraint(role_id, permission_id, name='uk_role_id_permission_id')
