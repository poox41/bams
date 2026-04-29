# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from sqlalchemy.orm import relationship
from sqlalchemy import Column, JSON, String, Boolean

from app.models.base import Base
from app.utils.enums import EnumType


class ComponentSourceEnum(EnumType):
    """
    组件来源枚举
    """

    BuildIn = ("buildIn", "内置组件")
    Customize = ("customize", "用户自定义")


class ComponentStatusEnum(EnumType):
    """
    组件状态枚举
    """

    Enable = ("enable", "启用")
    Unable = ("unable", "禁用")


class PublicEnum(EnumType):
    """
    组件公开状态枚举
    """

    Private = ("private", "私有")
    Protect = ("protect", "内部公开")
    Public = ("public", "公开")


class ComponentTypeEnum(EnumType):
    """
    组件类型枚举
    """

    # DataImport = ("dataImport", "数据导入")
    # DataCut = ("dataCut", "数据分割")
    # DataConvert = ("dataConvert", "数据转换")
    DataSet = ("dataSet", "数据组件")
    Algorithm = ("algorithm", "算法组件")
    Train = ("train", "训练组件")
    Validation = ("validation", "验证组件")


class ComponentIronEnum(EnumType):
    """
    组件类型对应icon
    """

    DataSet = ("icon-shuju1", "数据导入")
    # DataImport = ("icon-shuju1", "数据导入")
    # DataCut = ("icon-shuju1", "数据分割")
    # DataConvert = ("icon-shuju1", "数据转换")
    Algorithm = ("icon-suanfajiedian", "算法组件")
    Train = ("icon-xunlian", "训练组件")
    Validation = ("icon-yanzheng", "验证组件")


class CanvasStatusEnum(EnumType):
    """
    画布状态枚举
    """

    Waiting = ("WAITING", "待训练")
    Archived = ("ARCHIVED", "已归档")


class ComponentModel(Base):
    """
    可视化算法开发: 组件库数据模型
    """

    __tablename__ = "t_mds_component"
    name = Column(String(255, collation="utf8mb4_bin"), nullable=False, comment="组件名称")
    version = Column(String(45), nullable=False, comment="组件版本", default="")
    source = Column(String(32), nullable=False, comment="组件来源")
    type = Column(String(32), nullable=False, comment="组件类型")
    status = Column(String(32), nullable=False, comment="组件状态")
    no = Column(String(255), nullable=False, comment="组件编号")
    path = Column(String(255), nullable=False, default="", comment="组件存放位置")
    description = Column(String(255), nullable=True, comment="组件简介")
    is_only_one = Column(Boolean, nullable=False, comment="在画布中是否唯一")
    is_public = Column(String(32), default=PublicEnum.Protect, nullable=False, comment="组件是否公开")
    run_params = Column(JSON, nullable=True, comment="运行参数")
    input_params = Column(JSON, nullable=True, comment="输入参数")
    output_params = Column(JSON, nullable=True, comment="输出参数")
    framework_id = Column(String(255), nullable=True, comment="组件所属AI框架")
    framework = relationship(
        "Frameworks",
        foreign_keys=[framework_id],
        primaryjoin="Frameworks.id == ComponentModel.framework_id",
    )
    first_category_id = Column(String(255), nullable=True, index=True, comment="一级品类ID")
    first_category = relationship(
        "CategoryModel",
        foreign_keys=[first_category_id],
        primaryjoin="CategoryModel.id == ComponentModel.first_category_id",
    )

    second_category_id = Column(String(255), nullable=True, index=True, comment="二级品类ID")
    second_category = relationship(
        "CategoryModel",
        foreign_keys=[second_category_id],
        primaryjoin="CategoryModel.id == ComponentModel.second_category_id",
    )
    space_id = Column(String(255), nullable=False, comment="租户id", default="")
    space = relationship(
        "Space",
        foreign_keys=[space_id],
        primaryjoin="Space.id == ComponentModel.space_id",
        backref="component",
    )
    file_id = Column(String(255), nullable=False, default="", comment="组件模板文件ID")
    file = relationship(
        "UploadFileModel",
        foreign_keys=[file_id],
        primaryjoin="UploadFileModel.id == ComponentModel.file_id",
    )


class Canvas(Base):
    """
    可视化算法开发: 画布数据模型
    """

    __tablename__ = "t_mds_canvas"
    name = Column(String(255), nullable=False, comment="画布名称")
    space_id = Column(String(255), nullable=False, comment="租户ID")
    user_id = Column(String(255), nullable=False, comment="用户ID")
    user_name = Column(String(255), nullable=False, comment="用户名称")
    status = Column(String(32), nullable=False, comment="画布状态")
    description = Column(String(255), nullable=True, comment="画布简介")
    canvas_data = Column(JSON, nullable=True, comment="画布数据")
    algorithm_id = Column(String(255), nullable=False, comment="算法项目id")
    algorithm = relationship(
        "AlgorithmProject",
        foreign_keys=[algorithm_id],
        primaryjoin="AlgorithmProject.id == Canvas.algorithm_id",
        backref="canvas",
    )


BUILD_IN_COMPONENT_NOS = ["1", "2", "3", "4", "5", "6"]

DATA_TYPES = ["Dataset", "Net", "Model", "String", "Int", "Float"]
FIELD_TYPES = ["input", "select"]


class ComponentTypeToCategoryEnum(EnumType):
    """
    组件类型对应分类ID
    """

    DataSet = ("dataSet", ["2"])
    Algorithm = ("algorithm", ["3"])
    Train = ("train", ["4"])
    Validation = ("validation", ["5"])
