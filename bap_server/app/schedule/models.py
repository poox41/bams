from uuid import uuid4

from sqlalchemy import Boolean, Column, Integer, String, JSON
from app.models.base import Base
from app.utils.enums import EnumType


class JobTypeEnum(EnumType):
    Train = ("train", "训练任务")
    Compress = ("compress", "压缩任务")


class JobModel(Base):
    __tablename__ = "job"
    job_type = Column(String(64), default=JobTypeEnum.Train, comment="任务类型")
    training_id = Column(String(255), nullable=False, comment="训练id")
    resource_yamls = Column(JSON(255), nullable=False, comment="job定义文件")


class PriorityClassModel(Base):
    __tablename__ = "priority_class"
    name = Column(String(255), nullable=False, comment="优先级名称")
    value = Column(Integer, nullable=False, comment="值")
    global_default = Column(Boolean, nullable=False, comment="默认值")
    description = Column(String(255), nullable=False, comment="描述")
