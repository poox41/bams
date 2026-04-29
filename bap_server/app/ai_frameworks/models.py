# -*- coding: utf-8 -*-

"""
@Author  :
@FileName: models.py
@Software: PyCharm
@Time    : 2022/2/11 10:01 上午
"""
from sqlalchemy import Column, String, Boolean, JSON
from app.utils.enums import EnumType
from app.models.base import Base


class FrameworkType(EnumType):
    """框架类型"""

    PyTorch = ("PyTorch", "PyTorch")
    TensorFlow = ("TensorFlow", "TensorFlow")


class Frameworks(Base):
    __tablename__ = "t_mds_frameworks"
    name = Column(String(255), nullable=False, comment="算法框架名称", default="")
    frame_type = Column(String(255), nullable=False, comment="算法框架类型", default="")
    parameter = Column(JSON(255), nullable=False, comment="框架参数", default="")
    command = Column(String(255), nullable=True, comment="命令", default="")
    description = Column(String(255), nullable=True, comment="描述", default="")
    is_distributed = Column(Boolean, nullable=False, default=False, comment="是否分布式")