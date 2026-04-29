import time
from uuid import uuid4

from sqlalchemy import Boolean, Column, Integer, String, JSON, Text, Enum
from sqlalchemy.orm import backref, relationship
from app.models.base import Base
from app.utils.enums import EnumType


class LabelFormatTypeEnum(EnumType):
    """
    标注格式
    """

    VOC2017_TXT = ("VOC2017 txt", ["xml", "txt"])
    YOLOV5_TXT = ("YOLOv5 txt", ["yaml", "txt"])
    COCO_JSON = ("COCO json", ["json"])
    VOC_XML = ("VOC xml", ["xml"])
    IMAGE_FOLDER = ("ImageFolder", ["jpg", "png", "jpeg", "tif"])


class DatasetTypeEnum(EnumType):
    """
    数据集类型
    """

    TRAIN = ("train", "训练集")
    VALID = ("valid", "验证集")
    TEST = ("test", "测试集")


class ImportMethodEnum(EnumType):
    """
    导入方式
    """

    PUBLISH = ("publish", "系统发布")
    UPLOAD = ("upload", "外部文件")


class SearchModeEnum(EnumType):
    """
    源数据/标注文件
    """

    EQUAL = ("equal", "精确匹配")
    LIKE = ("like", "模糊匹配")


class PublishMethodEnum(EnumType):
    """
    源数据/标注文件
    """

    NEW = ("new", "新数据集")
    EXIST = ("exist", "现有数据集")


class LabelFileType(EnumType):
    JSON = ("json", ["json"])
    TXT = ("txt", ["txt"])
    XML = ("xml", ["xml"])


class DataSetAddress(Base):
    __tablename__ = "dataset_address"
    file_path_list = Column(JSON, nullable=True, comment="数据集路径列表")
    current_tenant_dataset_address = Column(String(255), nullable=False, comment="当前数据路径")


class DataSetModel(Base):
    __tablename__ = "t_dcs_dataset"
    name = Column(String(45, collation="utf8mb4_bin"), nullable=False, comment="数据集名称", default="")
    version = Column(String(45), nullable=False, comment="数据集版本", default="")
    description = Column(String(512), nullable=False, comment="描述信息", default="")
    space_id = Column(String(255), nullable=False, comment="租户id")
    user_id = Column(String(255), nullable=False, comment="用户id")
    user_name = Column(String(45), nullable=False, comment="用户", default="")
    data_type = Column(String(45), nullable=False, comment="数据类型", default="")
    data_number = Column(Integer, nullable=False, comment="数据类型", default=0)
    annotation_type = Column(String(45), nullable=False, comment="标注类型", default="")
    label_format = Column(String(45), nullable=False, comment="标注格式", default="")
    dataset_type = Column(String(45), nullable=False, comment="数据集类型", default="")
    import_method = Column(String(45), nullable=False, comment="数据导入方式", default="")
    publish_method = Column(String(45), nullable=False, comment="发布方式", default="")
    parent_dataset_id = Column(String(255), nullable=False, comment="父数据集id", default="")
    is_publish = Column(Boolean, nullable=False, default=False, comment="是否发布")
    is_preset = Column(Boolean, nullable=False, default=False, comment="是否为预设数据集")
    dataset_file_path = Column(String(255), nullable=False, comment="数据集路径文件路径", default="")
