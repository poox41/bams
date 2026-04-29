from uuid import uuid4

from sqlalchemy import Boolean, Column, Integer, String, JSON, Text
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.utils.enums import EnumType


class AnnotationTypeEnum(EnumType):
    """
    标注类型 or 模型类型
    """

    IMGDetect = ("img_detect", "图片检测")
    IMGCF = ("img_classification", "图片分类")
    TEXTCF = ("text_classification", "文本分类")


class TaskTypeEnum(EnumType):
    """
    数据类型枚举类
    """

    ALONE = ("alone", "单人")
    COLLABORATION = ("collaboration", "协作")


class TaskStatusEnum(EnumType):
    """
    数据类型枚举类
    """

    SUCCESS = ("success", "已创建")
    PUBLISHED = ("published", "已发布")
    FAIL = ("fail", "失败")


class AnnotationTaskModel(Base):
    """
    标注任务表
    """
    __tablename__ = "t_dcs_annotation_task"
    id = Column(String(255), primary_key=True, nullable=False, default=lambda: str(uuid4()), comment="主键")
    space_id = Column(String(255), nullable=False, comment="租户id")
    name = Column(String(45), nullable=False, comment="标注任务名称")
    user_id = Column(String(255), nullable=False, comment="用户id")
    user_name = Column(String(45), nullable=False, comment="用户名")
    data_workspace_id = Column(String(255), nullable=False, comment="工作区id")
    status = Column(String(45), nullable=False, default="", comment="标注任务状态")
    task_type = Column(String(45), nullable=False, default="", comment="任务类型")
    annotation_type = Column(String(45), nullable=False, default="", comment="标注类型")
    data_type = Column(String(45), nullable=False, default="", comment="数据类型")
    source_path = Column(String(255), nullable=False, comment="数据源地址")
    total = Column(Integer, nullable=False, comment="图片总数")
    annotated = Column(Integer, nullable=False, default=0, comment="已标注图片数量")
    label_used = Column(JSON, nullable=True, default=None, comment="已用标签组")
    manager = Column(String(45), nullable=False, default="", comment="任务管理者")
    workers = Column(JSON, nullable=True, default=None, comment="任务协作者")
    parent_annotation_task_id = Column(String(255), nullable=False, default="", comment="父任务id")
    space = relationship(
        "Space",
        foreign_keys=[space_id],
        primaryjoin="Space.id == AnnotationTaskModel.space_id",
    )
    user = relationship(
        "User",
        foreign_keys=[user_id],
        primaryjoin="User.id == AnnotationTaskModel.user_id",
    )


class AnnotationFilesModel(Base):
    """
    任务对应资源表
    """
    __tablename__ = "t_dcs_annotation_files"
    name = Column(String(255, collation="utf8mb4_bin"), nullable=False, comment="资源名称")
    path = Column(String(255), nullable=False, comment="资源路径")
    index = Column(Integer, nullable=False, comment="图片在该任务文件中的index")
    marked = Column(Boolean, nullable=False, default=False, comment="是否标注")
    annotation_task_id = Column(String(255), nullable=False, comment="所属task")
    thumbnail_path = Column(String(255), nullable=False, comment="缩略图地址")
    property = Column(JSON, nullable=True, default={}, comment="图片属性")
    # AnnotationTaskModel
    annotation_task = relationship(
        "AnnotationTaskModel",
        foreign_keys=[annotation_task_id],
        backref="annotation_picture",
        primaryjoin="AnnotationTaskModel.id == AnnotationFilesModel.annotation_task_id",
    )


class AnnotationLabelsModel(Base):
    """
    标注任务标签标签表
    """
    __tablename__ = "t_dcs_annotation_labels"
    # name
    name = Column(String(45, collation="utf8mb4_bin"), nullable=False, comment="标签名称")
    # 标注信息
    annotation_info = Column(JSON, nullable=True, default={}, comment="标注信息")
    # 图片资源id
    annotation_file_id = Column(String(36), nullable=True, comment="资源id")
    # 所属task
    annotation_task_id = Column(String(36), nullable=False, comment="所属任务id")

