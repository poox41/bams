from uuid import uuid4

from sqlalchemy import Column, JSON, String
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.utils.enums import EnumType




class ModelImagesModel(Base):
    """
    模型镜像model
    """

    __tablename__ = "t_mrs_model_images"

    id = Column(String(255), nullable=False, default=lambda: str(uuid4()), primary_key=True, comment="模型镜像任务id")
    name = Column(String(255, collation="utf8mb4_bin"), nullable=False, default="", comment="模型镜像任务名称")
    space_id = Column(String(255), comment="项目组id")
    model_repo_id = Column(String(255), nullable=False, comment="模型仓库id")
    model_version_id = Column(String(255), nullable=False, comment="模型仓库版本id")
    predict_framework = Column(String(45), nullable=False, default="", comment="推理框架")
    registry_url = Column(String(255), nullable=False, default="", comment="镜像仓地址")
    registry_username = Column(String(45), nullable=False, default="", comment="镜像仓用户名")
    registry_password = Column(String(45), nullable=False, default="", comment="镜像仓密码")
    image_name = Column(String(45), nullable=False, default="", comment="镜像名")
    image_version = Column(String(45), nullable=False, default="", comment="镜像版本")
    container_resource_json = Column(JSON, nullable=True, default={}, comment="容器资源配置")
    predict_path = Column(String(512), default="", nullable=False, comment="模型镜像打包目录")
    setting = Column(JSON, nullable=True, default={}, comment="模型配置")
    description = Column(String(512), nullable=True, default="", comment="描述信息")
    user_id = Column(String(255), nullable=False, default="", comment="用户id")
    username = Column(String(512), default="", nullable=False, comment="用户名")
    model_repo = relationship(
        "ModelRepositoryModel",
        foreign_keys=[model_repo_id],
        primaryjoin="ModelImagesModel.model_repo_id == ModelRepositoryModel.id",
    )
    model_version = relationship(
        "ModelRepoVersionModel",
        foreign_keys=[model_version_id],
        primaryjoin="ModelImagesModel.model_version_id == ModelRepoVersionModel.id",
    )


# class ImagesRegistryAccountModel(Base):
#     """
#     镜像仓model
#     """
#     id = Column(String(255), nullable=False, default=lambda: str(uuid4()), primary_key=True, comment="模型镜像任务id")
#     name = Column(String(255, collation="utf8mb4_bin"), nullable=False, default="", comment="模型镜像任务名称")
#     space_id = Column(String(255), comment="项目组id")
#     registry_url = Column(String(255), nullable=False, default="", comment="镜像仓地址")
#     registry_username = Column(String(45), nullable=False, default="", comment="镜像仓用户名")
#     registry_password = Column(String(45), nullable=False, default="", comment="镜像仓密码")
#     user_id = Column(String(255), nullable=False, default="", comment="用户id")
#     username = Column(String(512), default="", nullable=False, comment="用户名")
#     model_image_id = Column(String(255), nullable=False, default="", comment="用户id")
