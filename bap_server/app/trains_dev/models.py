# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/10 下午3:56
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.mysql.types import DOUBLE
from sqlalchemy import Column, JSON, String

from app.models.base import Base
from app.utils.enums import EnumType


class TrainStatusEnum(EnumType):
    """
    训练状态
    """

    Ready = ("READY", "等待创建")
    Waiting = ("WAITING", "资源不足，排队中")
    Creating = ("CREATING", "任务创建中")
    Running = ("RUNNING", "任务运行中")
    Stopped = ("STOP", "任务终止")
    Cancel = ("CANCEL", "任务已删除")
    Success = ("SUCCESS", "任务完成")
    Failed = ("FAILED", "任务失败")


class TrainDevModel(Base):
    __tablename__ = "t_mds_train"
    name = Column(String(255, collation="utf8mb4_bin"), nullable=False, default="", comment="训练任务名称")
    space_id = Column(String(255), nullable=False, default="", comment="租户id")
    user_id = Column(String(255), nullable=False, default="", comment="用户id")
    username = Column(String(255), nullable=False, default="", comment="用户")
    canvas_id = Column(String(255), nullable=True, default="", comment="画布id")
    # running_status = Column(String(255), nullable=False, default="", comment="运行状态")
    running_time = Column(String(255), nullable=False, default="", comment="运行时长")
    start_time = Column(String(255), nullable=False, default="", comment="开始时间")
    end_time = Column(String(255), nullable=False, default="", comment="结束时间")
    code_file_path = Column(String(255), nullable=True, comment="代码路径")
    dataset_file_path = Column(String(255), nullable=False, default="", comment="数据集目录")
    output_result_path = Column(String(255), nullable=False, default="", comment="输出目录")
    run_command = Column(String(255), nullable=False, default="", comment="运行指令")
    container_resource_json = Column(JSON, nullable=True, comment="容器资源配置")
    description = Column(String(255), nullable=False, default="", comment="描述")
    model_precision = Column(DOUBLE, nullable=True, comment="模型精确率")
    model_accuracy = Column(DOUBLE, nullable=True, comment="模型准确率")
    algorithm_id = Column(String(255), nullable=False, default="", comment="算法项目id")
    algorithm = relationship(
        "AlgorithmProject",
        foreign_keys=[algorithm_id],
        primaryjoin="AlgorithmProject.id == TrainDevModel.algorithm_id",
        backref="trains_dev",
    )
    algorithm_version_id = Column(String(255), nullable=False, default="", comment="算法版本id")
    algorithm_version = relationship(
        "AlgorithmVersion",
        foreign_keys=[algorithm_version_id],
        primaryjoin="AlgorithmVersion.id == TrainDevModel.algorithm_version_id",
        backref="trains_dev",
    )
    dataset_id = Column(String(255), nullable=False, default="", comment="数据集id")
    dataset = relationship(
        "DataSetModel",
        foreign_keys=[dataset_id],
        primaryjoin="DataSetModel.id == TrainDevModel.dataset_id",
        backref="trains_dev",
    )
    framework_id = Column(String(255), nullable=False, default="", comment="框架id")
    framework = relationship(
        "Frameworks",
        foreign_keys=[framework_id],
        primaryjoin="Frameworks.id == TrainDevModel.framework_id",
        backref="trains_dev",
    )
    space = relationship(
        "Space",
        foreign_keys=[space_id],
        primaryjoin="Space.id == TrainDevModel.space_id",
        backref="trains_dev",
    )
