from uuid import uuid4

from sqlalchemy import Column, Integer, String, JSON,TEXT
from sqlalchemy.orm import relationship

from app.models.base import Base


class VideoframeTaskModel(Base):
    """
    视频抽帧任务model
    """

    __tablename__ = "t_dcs_videoframe_task"
    id = Column(String(255), primary_key=True, nullable=False, default=lambda: str(uuid4()), comment="任务id")
    name = Column(String(45, collation="utf8mb4_bin"), nullable=False, default="", comment="任务名")
    space_id = Column(String(255), nullable=False, default="", comment="租户id")
    user_id = Column(String(255), nullable=False, default="", comment="用户id")
    data_workspace_id = Column(String(255), nullable=False, default="", comment="所属工作区id")
    video_name = Column(String(255), nullable=False, default="", comment="视频名称")
    videoframe_temp_path = Column(String(255), nullable=False, default="", comment="抽帧临时任务文件路径")
    videoframe_type = Column(String(45), nullable=False, default="", comment="视频抽帧类型")
    videoframe_parameters = Column(TEXT, nullable=False, default="", comment="视频抽帧参数")
    job_config = Column(JSON, nullable=False, default={}, comment="Job配置参数")
    container_resource_json = Column(JSON, nullable=False, default={}, comment="配置资源参数")
    status = Column(String(45), nullable=False, default="", comment="状态")
    total = Column(Integer, nullable=False, default=0, comment="图片总数")
    framed = Column(Integer, nullable=False, default=0, comment="已抽取图片数量")
    space = relationship("Space", foreign_keys=[space_id], primaryjoin="Space.id == VideoframeTaskModel.space_id",)
    user = relationship("User", foreign_keys=[user_id], primaryjoin="User.id == VideoframeTaskModel.user_id",)

