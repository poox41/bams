from sqlalchemy import Column, JSON, String, Boolean
from app.models.base import Base
from app.utils.enums import EnumType


class MicroServiceType(EnumType):
    Father = ("father", "父容器服务")
    Child = ("child", "子容器服务")


class MicroModel(Base):
    """
    微服务列表
    """

    __tablename__ = "t_cms_micro_service"
    service_name = Column(String(128), nullable=False, comment="服务名")
    service_host = Column(String(255), nullable=False, comment="服务主机")
    service_type = Column(String(45), nullable=False, default=MicroServiceType.Child, comment="微服务类型")
    is_disable = Column(Boolean, nullable=False, default=False, comment="服务不可用")
    desc = Column(String(512), nullable=False, default="", comment="描述")
