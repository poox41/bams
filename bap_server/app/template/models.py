# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: models.py
@Software: PyCharm
@Time    : 2022/2/11 1:36 下午
"""
from sqlalchemy import Column, String, Boolean, TEXT, Integer
from sqlalchemy.orm import relationship

from app.utils.enums import EnumType
from app.models.base import Base


class TemplateStatusEnum(EnumType):
    """
    模板状态枚举
    """

    Enable = (True, "启用")
    Unable = (False, "禁用")


class PublicEnum(EnumType):
    """
    模板公开状态枚举
    """

    Private = ("private", "私有")
    Protect = ("protect", "内部公开")
    Public = ("public", "公开")


class TemplateSourceEnum(EnumType):
    """
    模板来源枚举
    """

    BuildIn = ("buildIn", "内置模板")
    Customize = ("customize", "用户自定义")


class TemplateTypeEnum(EnumType):
    """
    模板类型枚举
    """

    Algorithm = ("algorithm", "算法模板")
    Compress = ("compress", "压缩模板")


class CodeTemplate(Base):
    __tablename__ = "t_mds_code_template"
    id = Column(Integer, primary_key=True, autoincrement=True, default=0)
    name = Column(String(255), nullable=False, comment="代码模板名称", default="")
    path = Column(String(255), nullable=False, comment="模板代码路径", default="")
    description = Column(String(255), nullable=False, comment="代码模板描述", default="")
    status = Column(Boolean, nullable=False, default=True, comment="模板状态可以用或者不可用")

    content = Column(TEXT, nullable=False, default="", comment="富文本编辑内容")
    type = Column(String(32), nullable=False, default="", comment="模板类型")
    source = Column(String(32), nullable=False, default="", comment="模板来源")
    is_public = Column(String(32), default=PublicEnum.Protect, nullable=False, comment="模板是否公开")
    version = Column(String(45), nullable=False, comment="模板版本", default="")
    user_id = Column(String(255), nullable=False, comment="用户id", default="")
    username = Column(String(255), nullable=False, comment="用户名称", default="")
    space_id = Column(String(255), nullable=False, comment="项目组id", default="")
    space = relationship(
        "Space",
        foreign_keys=[space_id],
        primaryjoin="Space.id == CodeTemplate.space_id",
    )
    file_id = Column(String(255), nullable=False, default="", comment="代码模板文件ID")
    file = relationship(
        "UploadFileModel",
        foreign_keys=[file_id],
        primaryjoin="UploadFileModel.id == CodeTemplate.file_id",
    )
    framework_id = Column(String(255), nullable=False, comment="AI框架id", default="")
    framework = relationship(
        "Frameworks",
        foreign_keys=[framework_id],
        primaryjoin="Frameworks.id == CodeTemplate.framework_id",
    )