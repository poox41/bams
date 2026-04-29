# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:35
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from uuid import uuid4

from sqlalchemy import Column, String, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.models.base import Base


class CategoryModel(Base):
    """
    DAP 通用分类系统
    """
    __tablename__ = "t_cms_category"
    id = Column(String(255), primary_key=True, nullable=False, default=lambda: str(uuid4()), comment="主键")
    name = Column(String(255), nullable=False, comment="品类名称")
    code = Column(String(128), nullable=True, comment="品类编码")
    depth = Column(Integer, default=0, nullable=False, comment="深度")
    order_id = Column(Integer, default=0, nullable=False, comment="顺序ID")
    remark = Column(String(255), nullable=True, comment="备注")

    parent_id = Column(String(64), ForeignKey('t_cms_category.id'), index=True, nullable=True, comment="父级ID")
    parent = relationship(lambda: CategoryModel, remote_side=id, backref='sub_category')
