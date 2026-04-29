# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/18 上午10:35
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from sqlalchemy import Column, String, JSON
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.utils.enums import EnumType

SCHEDULER_CALLBACK_URL = "/v1/scheduler/callback"


class TaskTypeEnum(EnumType):
    Workbench = ("workbench", "算法工作台")
    CompressWorkbench = ("compress_workbench", "压缩工作台")
    Train = ("train", "训练任务")
    Compress = ("compress", "压缩任务")
    PredictServer = ("predictServer", "模型推理")
    Service = ("service", "模型服务")
    Image = ("image", "模型镜像")
    ImgEnhancement = ("imgEnhancement", "批量图像增强")
    VideoFrame = ("videoFrame", "视频抽帧")


class TaskStatusEnum(EnumType):
    Ready = ("READY", "等待创建")
    Waiting = ("WAITING", "任务排队中")
    Creating = ("CREATING", "任务创建中")
    Pending = ("PENDING", "调度失败")
    Running = ("RUNNING", "任务运行中")
    Stopped = ("STOP", "任务终止")
    Cancel = ("CANCEL", "排队取消")
    Success = ("SUCCESS", "任务完成")
    Failed = ("FAILED", "任务失败")
    Deleted = ("DELETED", "任务已删除")


class TaskModel(Base):
    """
    class: 统计发送到调度服务的所有任务
    """

    __tablename__ = "t_cms_task"
    task_id = Column(String(255), nullable=False, comment="任务ID")
    task_name = Column(String(255), default="", comment="任务名称")
    task_type = Column(String(64), nullable=False, default=TaskTypeEnum.Train, comment="任务类型")
    task_status = Column(String(64), nullable=False, default=TaskStatusEnum.Waiting, comment="任务状态")
    space_id = Column(String(128), nullable=False, comment="租户ID")
    user_id = Column(String(128), nullable=False, comment="用户ID")
    task_config = Column(JSON, nullable=False, comment="任务配置")
    msg = Column(String(512), nullable=False, default="", comment="任务日志")

    user = relationship(
        "User",
        foreign_keys=[user_id],
        primaryjoin="TaskModel.user_id == User.id",
        backref="tasks",
    )
