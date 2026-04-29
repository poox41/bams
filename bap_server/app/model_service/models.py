from uuid import uuid4

from sqlalchemy import Column, String, JSON
from sqlalchemy.orm import relationship

from app.model_repo.models import ModelPredictType
from app.models.base import Base
from app.utils.enums import EnumType


class ModelServiceTypeEnum(EnumType):
    """
    模型推理服务项目类型
    """

    Local = ("local", "本地部署")


class ModelServiceModel(Base):
    """
    模型推理任务表
    """

    __tablename__ = "t_mrs_model_service"
    id = Column(String(255), nullable=False, default=lambda: str(uuid4()), primary_key=True, comment="模型服务服务关联id")
    name = Column(String(255, collation="utf8mb4_bin"), nullable=False, default="", comment="模型服务名称")
    space_id = Column(String(255), comment="项目组id")
    model_repo_id = Column(String(255), nullable=False, comment="模型仓库id")
    model_version_id = Column(String(255), nullable=False, comment="模型仓库版本id")
    predict_framework = Column(String(45), nullable=False, default="", comment="推理框架")
    service_type = Column(String(45), nullable=False, default="", comment="服务类型")
    container_resource_json = Column(JSON, nullable=True, default={}, comment="容器资源配置")
    predict_path = Column(String(512), default="", nullable=False, comment="模型服务工作目录")
    setting = Column(JSON, nullable=True, default={}, comment="模型服务配置")
    description = Column(String(512), nullable=True, default="", comment="描述信息")
    user_id = Column(String(255), nullable=False, default="", comment="用户id")
    username = Column(String(512), default="", nullable=False, comment="用户名")
    model_repo = relationship(
        "ModelRepositoryModel",
        foreign_keys=[model_repo_id],
        primaryjoin="ModelServiceModel.model_repo_id == ModelRepositoryModel.id",
    )
    model_version = relationship(
        "ModelRepoVersionModel",
        foreign_keys=[model_version_id],
        primaryjoin="ModelServiceModel.model_version_id == ModelRepoVersionModel.id",
    )
