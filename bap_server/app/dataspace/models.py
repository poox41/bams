from sqlalchemy import Column, Integer, String

from app.models.base import Base
from app.utils.enums import EnumType


class DataSourceTypeEnum(EnumType):
    """
    创建工作区 区分数据来源
    """
    Directory = ("directory", "数据目录")
    Api = ("api", "api接口")


class DataWSStatusEnum(EnumType):
    """数据工作区状态

    Args:
        EnumType ([type]): [description]
    """

    Creating = ("creating", "创建中")
    Success = ("success", "完成")


class DataWorkSpaceModel(Base):
    """
    数据工作区表
    """

    __tablename__ = "t_dcs_data_workspace"
    name = Column(String(128, collation="utf8mb4_bin"), nullable=False, comment="数据工作区名称", default="")
    space_id = Column(String(36), nullable=False, comment="租户id", default="")
    source_path = Column(String(512), nullable=False, default="", comment="工作区数据源路径")
    dst_path = Column(String(512), nullable=False, default="", comment="工作区目标路径")
    desc = Column(String(512), nullable=False, default="", comment="描述")
    file_count = Column(Integer, nullable=False, default=0, comment="文件个数")
    status = Column(String(16), nullable=False, default="", comment="工作区状态")
    user_id = Column(String(255), nullable=False, comment="用户id", default="")
    user_name = Column(String(45), nullable=False, comment="用户名", default="")
    data_source_type = Column(String(24), nullable=False, comment="directory数据目录、api远程接口", default="")


class DataToolEnum(EnumType):
    """工具栏"""

    TImgEnhancement = ("t_img_enhancement", "图像增强")
    TImgBatchEnhancement = ("t_batch_img_enhancement", "批量图像增强")
    TVideoDrawFrame = ("t_video_draw_frame", "视频抽帧")
    TImgDetect = ("t_img_detect", "图片检测标注")
    TImgClassification = ("t_img_classification", "图片分类标注")
    TTextDetect = ("t_text_detect", "文本检测标注")
    TTextClassification = ("t_text_classification", "文本分类标注")


class TaskType(EnumType):
    """参数"""

    Workspace = ("workspace", "t_img_enhancement、 t_video_draw_frame")
    ImgDetect = ("img_detect", "t_img_detect、t_img_enhancement")
    ImgClassification = ("img_classification", "t_img_classification、t_img_enhancement")
    TextDetect = ("text_detect", "t_text_detect、t_img_enhancement")
    TextClassification = ("text_classification", "t_text_detect")
