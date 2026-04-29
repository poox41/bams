from uuid import uuid4

from sqlalchemy import Boolean, Column, Integer, String, JSON
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.utils.enums import EnumType


class EnhancementTaskModel(Base):
    __tablename__ = "t_dcs_enhancement_task"
    id = Column(String(255), primary_key=True, nullable=False, default=lambda: str(uuid4()), comment="增强任务id")
    name = Column(String(45, collation="utf8mb4_bin"), nullable=False, default="", comment="增强任务名")
    space_id = Column(String(255), nullable=False, default="", comment="租户id")
    user_id = Column(String(255), nullable=False, default="", comment="用户id")
    data_workspace_id = Column(String(255), nullable=False, default="", comment="所属工作区id")
    enhancement_temp_path = Column(String(255), nullable=False, default="", comment="增强临时任务文件路径")
    enhanced_parameters = Column(JSON, nullable=False, default={}, comment="图片增强参数")
    job_config = Column(JSON, nullable=False, default={}, comment="Job配置参数")
    container_resource_json = Column(JSON, nullable=False, default={}, comment="配置资源参数")
    status = Column(String(45), nullable=False, default="", comment="状态")
    total = Column(Integer, nullable=False, default=0, comment="图片总数")
    enhanced = Column(Integer, nullable=False, default=0, comment="已增强图片数量")
    space = relationship("Space", foreign_keys=[space_id], primaryjoin="Space.id == EnhancementTaskModel.space_id",)
    user = relationship("User", foreign_keys=[user_id], primaryjoin="User.id == EnhancementTaskModel.user_id",)


class EnhancementPictureModel(Base):
    __tablename__ = "t_dcs_enhancement_picture"
    #
    id = Column(Integer, nullable=False, primary_key=True, autoincrement=True, comment="增强图片id")
    name = Column(String(100), nullable=False, default="", comment="增强图片名称")
    path = Column(String(255), nullable=False, default="", comment="源文件路径")
    enhancement_temp_path = Column(String(255), nullable=False, default="", comment="增强强后的结果文件路径,")
    index = Column(Integer, nullable=False, default=0, comment="图片在该任务图片中的index")
    enhancement_info = Column(JSON, nullable=False, default={}, comment="已标注图片信息")
    is_enhanced = Column(Boolean, nullable=False, default=False, comment="是否已标注")
    enhancement_task_id = Column(String(255), nullable=False, default="", comment="所属task")
    enhancement_task = relationship(
        "EnhancementTaskModel",
        foreign_keys=[enhancement_task_id],
        backref="enhancement_picture",
        primaryjoin="EnhancementTaskModel.id == EnhancementPictureModel.enhancement_task_id",
    )


# class EnhancementStatusEnum(EnumType):
#     """增强任务状态
#
#     Args:
#         EnumType ([type]): [description]
#     """
#
#     CREATING = ("creating", "创建中")
#     RUNNING = ("runing", "正在运行")
#     PENDING = ("pending", "等待")
#     SUCCESS = ("success", "成功")
#     FAILED = ("failed", "失败")
