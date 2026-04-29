#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/17 11:15
"""
from sqlalchemy import Column, String, JSON, DATETIME, DECIMAL
from sqlalchemy.dialects.mysql import DOUBLE
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.utils.enums import EnumType


class CompressTaskType(EnumType):
    """压缩任务类型"""

    Edit = ("Edit", "编辑模式")
    Interaction = ("Interaction", "交互模式")


class CompressStrategyEnum(EnumType):
    """
    模型压缩策略
    """
    Custom = ("custom", "自定义")
    Pruning = ("pruning", "剪枝")
    Quantization = ("quantization", "量化")
    Distilling = ("distilling", "蒸馏")


class PruningModeEnum(EnumType):
    """
    剪枝模式
    """
    Sparse = ("Sparse", "稀疏化")
    Prune = ("Prune", "剪枝")
    FineTuning = ("FineTuning", "微调")


class CompressSourceTypeEnum(EnumType):
    """
    压缩模型来源
    """

    ModelVer = ("model_version", "来源模型仓库版本")
    CompressVer = ("compress_version", "来源压缩版本")


class CompressTaskStatus(EnumType):
    """模型压缩任务状态"""

    Ready = ("READY", "等待创建")
    Waiting = ("WAITING", "资源不足，排队中")
    Creating = ("CREATING", "任务创建中")
    Running = ("RUNNING", "任务运行中")
    Stopped = ("STOP", "任务终止")
    Cancel = ("CANCEL", "任务已删除")
    Success = ("SUCCESS", "任务完成")
    Failed = ("FAILED", "任务失败")

class CompressVerCodeFrom(EnumType):
    """
    模型压缩版本代码来源
    """

    WorkBench = ("workbench", "工作台")
    ParentVer = ("parent_ver", "压缩来源版本")


class PruningOperate(EnumType):
    """
    剪枝操作枚举
    """

    Sparse = ("Sparse", "稀疏化操作")
    Pruning = ("Pruning", "剪枝操作")
    FineTuning = ("FineTuning", "微调操作")


class ModelCompressProject(Base):
    __tablename__ = "t_mds_compress_project"
    space_id = Column(String(255), nullable=False, comment="租户id", default="")
    name = Column(String(60), nullable=False, default='', comment="压缩项目名称")
    source_model_name = Column(String(60), nullable=False, comment="源模型名称", default="")

    model_repo_id = Column(String(255), nullable=False, comment="模型仓库id", default="")
    model_version_id = Column(String(255), nullable=False, comment="模型版本id", default="")

    compress_template = Column(String(255), nullable=True, comment="压缩模板", default="yolov5")

    compress_type = Column(String(50), nullable=False, comment="压缩模式", default=CompressTaskType.Edit)
    user_id = Column(String(255), nullable=False, comment="用户id", default="")
    username = Column(String(255), nullable=False, comment="用户名称", default="")
    model_precision = Column(DOUBLE, nullable=True, comment="模型精确率")
    model_repo = relationship(
        "ModelRepositoryModel",
        foreign_keys=[model_repo_id],
        primaryjoin="ModelRepositoryModel.id == ModelCompressProject.model_repo_id",
    )
    model_version = relationship(
        "ModelRepoVersionModel",
        foreign_keys=[model_version_id],
        primaryjoin="ModelRepoVersionModel.id == ModelCompressProject.model_version_id",
    )
    ai_framework_id = Column(String(255), nullable=False, default="", comment="框架id")
    framework = relationship(
        "Frameworks",
        foreign_keys=[ai_framework_id],
        primaryjoin="Frameworks.id == ModelCompressProject.ai_framework_id",
        backref="model_compress_project",
    )

    dataset_id = Column(String(255), nullable=False, default="", comment="数据集id")
    dataset = relationship(
        "DataSetModel",
        foreign_keys=[dataset_id],
        primaryjoin="DataSetModel.id == ModelCompressProject.dataset_id",
        backref="model_compress_projecn",
    )


class ModelCompressVersion(Base):
    __tablename__ = "t_mds_compress_version"
    compress_project_id = Column(String(255), nullable=False, comment="模型压缩项目id")
    compress_version = Column(String(64), default="1.0", nullable=False, comment="模型压缩版本")
    strategy = Column(String(64), default="distilling", nullable=False, comment="模型压缩策略 CompressStrategyEnum")
    compress_source = Column(
        String(64), default=CompressSourceTypeEnum.CompressVer, nullable=False, comment="压缩模型来源 CompressSourceTypeEnum"
    )
    parent_version = Column(String(64), default="1.0", nullable=False, comment="压缩来源版本")
    parent_version_id = Column(String(255), default="", nullable=False, comment="压缩来源版本记录id")
    model_path = Column(String(256), nullable=False, default='', comment="模型路径")
    code_path = Column(String(256), nullable=True, default='', comment="代码路径")
    result_path = Column(String(256), nullable=True, default='', comment="压缩结果路径")

    compress_parameter = Column(JSON, nullable=True, default={}, comment="压缩参数")
    job_config = Column(JSON, nullable=False, default={}, comment="Job配置参数")
    container_resource_json = Column(JSON, nullable=False, default={}, comment="配置资源参数")
    status = Column(String(50), default=CompressTaskStatus.Creating, comment="压缩版本状态")
    space_id = Column(String(255), comment="项目组id")
    namespace = Column(String(64), comment="缓存一个namespace用于任务状态查询")

    model_precision = Column(DOUBLE, nullable=True, comment="模型精确率")
    model_accuracy = Column(DOUBLE, nullable=True, comment="模型准确率")
    model_compression = Column(DOUBLE, nullable=True, comment="模型压缩率")
    start_time = Column(String(255), nullable=False, default="", comment="开始时间")
    end_time = Column(String(255), nullable=False, default="", comment="结束时间")

    compress_project = relationship(
        "ModelCompressProject",
        foreign_keys=[compress_project_id],
        primaryjoin="ModelCompressProject.id == ModelCompressVersion.compress_project_id",
    )

    dataset_id = Column(String(255), nullable=False, default="", comment="数据集id")
    dataset = relationship(
        "DataSetModel",
        foreign_keys=[dataset_id],
        primaryjoin="DataSetModel.id == ModelCompressVersion.dataset_id",
        backref="model_compress_version",
    )

    space = relationship(
        "Space",
        foreign_keys=[space_id],
        primaryjoin="Space.id == ModelCompressVersion.space_id",
        backref="model_compress_version",
    )
