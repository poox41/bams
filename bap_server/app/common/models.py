from uuid import uuid4

from sqlalchemy import Boolean, Column, Integer, String, JSON
from app.models.base import Base


class GpuTypeModel(Base):
    __tablename__ = "gpu_type"
    name = Column(String(255), nullable=False, comment="gpu类型名称")
    value = Column(String(255), nullable=False, comment="gpu值")
    description = Column(String(255), nullable=False, comment="描述")
