from uuid import uuid4

from app.models.base import Base
from sqlalchemy import BigInteger, Column, String, Text, Boolean, DATETIME, Integer
from app.utils.enums import EnumType


class FileType(EnumType):
    """
    文件类型
    """

    Normal = ("normal", "普通文件")
    ModelCode = ("model_code", "模型代码")
    AlgorithmCode = ("algorithm_code", "算法代码")
    SelectFillAnswer = ("select_fill_answer", "选择填空答案")
    DocSolution = ("doc", "文档类型提交")
    Private = ("private", "私有文件")
    Tmp = ("tmp", "私有文件")
    DataSet = ("dataset", "数据集文件")
    DataSetList = ("dataset_list", "数据集文件清单")
    Script = ("script", "脚本")


class FileStatus(EnumType):
    """
    文件状态
    """

    UnConfirm = ("un_confirm", "没有确认的")
    Allow = ("allow", "可用的")
    Abandon = ("abandon", "禁用的")


class StorageType(EnumType):
    """
    文件状态
    """

    S3 = ("oss", "s3存储")
    NFS = ("nfs", "nfs文件存储")


class UploadFileModel(Base):
    __tablename__ = "t_cms_upload_files"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    space_id = Column(String(128), nullable=False, default="", comment="文件所属space")
    filename = Column(String(128), nullable=False, default="", comment="文件名")
    file_type = Column(String(32), nullable=True, default=FileType.Normal, comment="文件类型")
    suffix = Column(String(255), nullable=True, comment="文件后缀")
    file_size = Column(BigInteger(), nullable=True, comment="文件大小")
    storage_type = Column(String(64), nullable=True, comment="存储类型")
    file_path = Column(String(255), nullable=True, comment="文件路径")
    file_status = Column(String(32), nullable=True, default=FileStatus.Allow, comment="文件状态")
