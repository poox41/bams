# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: models.py
@Software: PyCharm
@Time    : 2021/12/28 11:03 上午
"""


from sqlalchemy import Column, String, Integer

from app.models.base import Base


class TagGroupModel(Base):
    __tablename__ = "t_tag_group"
    label_group_name = Column(String(45, collation="utf8mb4_bin"), nullable=False, comment="标签组名称", default='')
    description = Column(String(255), nullable=True, comment="描述信息", default='')
    space_id = Column(String(255), nullable=False, comment="租户id", default='')
    user_id = Column(String(255), nullable=False, comment="用户id", default='')
    user_name = Column(String(45), nullable=False, comment="用户名", default='')
    label_count = Column(Integer, nullable=False, comment="标签个数", default=0)


class TagLabelModel(Base):
    __tablename__ = "t_tag_label"
    tag_group_id = Column(String(255), nullable=False, comment="标签组id", default='')
    label_name = Column(String(255, collation="utf8mb4_bin"), nullable=False, comment="标签名称", default='')
    space_id = Column(String(255), nullable=False, comment="租户id", default='')
