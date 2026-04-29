from email.policy import default
from enum import unique
from uuid import uuid4
import uuid

from sqlalchemy import Boolean, Column, Integer, String, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.mysql import DOUBLE
from sqlalchemy.sql.sqltypes import DATETIME

from app.models.base import Base
from app.annotation.models import AnnotationTypeEnum
from app.utils.enums import EnumType


ModelSuffix = ["onnx", "pb", "pbtxt", "pth", "pt", "pkl", "ckpt"]


class CompressTaskStatus(EnumType):
    """模型压缩任务状态"""

    Ready = ("ready", "等待运行")
    Creating = ("creating", "压缩任务创建中")
    Pending = ("pending", "运行挂起：压缩任务创建中")
    Running = ("running", "压缩任务运行中")
    Stopping = ("stopping", "压缩任务终止中")
    Completed = ("completed", "压缩任务执行完成")
    Success = ("success", "压缩任务执行成功")
    Failed = ("failed", "训练失败")
    Insufficient = ("insufficient", "资源不足，排队中")
    UnKnow = ("unkonw", "状态未知")


class CompressVerCodeFrom(EnumType):
    """
    模型压缩版本代码来源
    """

    WorkBench = ("workbench", "工作台")
    ParentVer = ("parent_ver", "压缩来源版本")


class ModelRepoWSEnum(EnumType):
    """
    模型仓库工作区
    """

    ModelRepo = ("model", "模型仓库记录工作区")
    ModelVer = ("model_ver", "模型仓库记录版本工作区")
    ModelVerCode = ("model_ver_code", "模型仓库记录版本代码区")
    ModelVerModel = ("model_ver_model", "模型仓库记录版本模型区")
    CompressVer = ("compress_ver", "模型压缩工作区")
    CompressVerModel = ("compress_ver_model", "模型压缩版本的模型区")
    CompressVerCode = ("compress_ver_code", "模型压缩版本代码区")
    CompressVerRes = ("compress_ver_res", "模型压缩版本结果区")
    ModelWorkbench = ("model_workbench", "模型仓库工作台区")
    ModelWorkbenchCode = ("model_workbench_code", "模型仓库工作台代码区")
    ModelWorkbenchRes = ("model_workbench_res", "模型仓库工作台结果区")


class CompressStrategyEnum(EnumType):
    """
    模型压缩策略
    """

    Pruning = ("pruning", "剪枝")
    Quantization = ("quantization", "量化")
    Distilling = ("distilling", "蒸馏")


class ModelSourceTypeEnum(EnumType):
    """
    模型来源
    """

    Local = ("local", "本地上传")
    Training = ("training", "训练任务")
    Compress = ("compress", "压缩任务")


class AIModelTypeEnum(EnumType):
    """
    模型类型
    """

    IMGDetect = ("img_detect", "图片检测")
    IMGCF = ("img_classification", "图片分类")
    TEXTDetect = ("text_detect", "文本检测")


class AIFrameWorkTypeEnum(EnumType):
    """
    模型上传支持类型
    """

    TF = ("tensorflow", "Tensorflow")
    PT = ("pytorch", "Pytorch")


class PTModelFileTypeEnum(EnumType):
    """
    pytorch支持模型类型
    """

    Origin = ("origin", "原始模型")
    TorchScript = ("torchscript", "torchscript")


class TFModelFileTypeEnum(EnumType):
    """
    tensorflow支持模型类型
    """

    SavedModel = ("savedmodel", "SavedModel")


class ModelUploadFileEnum(EnumType):
    """
    模型上传文件类型
    """

    Model = ("model", "模型文件")
    Tag = ("tag", "标签文件")
    Setting = ("setting", "配置文件")


class CompressSourceTypeEnum(EnumType):
    """
    压缩模型来源
    """

    ModelVer = ("model_version", "来源模型仓库版本")
    CompressVer = ("compress_version", "来源压缩版本")


class ModelPredictType(EnumType):
    """
    模型推理服务类型
    """

    TritonAMD64 = ("triton-amd64", "TritonAMD64推理框架")
    TritonARM64 = ("triton-arm64", "TritonARM64推理框架")
    TritonDceAMD64 = ("triton-dce-amd64", "DceAMD64推理框架")
    TritonDceARM64 = ("triton-dce-arm64", "DceARM64推理框架")


class ModelPredictProjectType(EnumType):
    """
    模型推理服务项目类型
    """

    Predict = ("predict", "模型在线推理")
    Serving = ("serving", "模型服务")


class ModelRepositoryModel(Base):
    """
    模型仓库表
    """

    __tablename__ = "t_mrs_model_repo"
    id = Column(String(255), primary_key=True, nullable=False, default=lambda: str(uuid4()), comment="主键")
    space_id = Column(String(36), nullable=False, default="", comment="租户id")
    model_name = Column(String(64, collation="utf8mb4_bin"), nullable=False, default="", comment="模型名称")
    model_type = Column(String(64), nullable=False, default="", comment="模型类型")
    desc = Column(String(512), nullable=False, default="", comment="描述")
    user_id = Column(String(255), nullable=False, comment="用户id")
    username = Column(String(45), nullable=False, comment="用户", default="")
    space = relationship(
        "Space",
        foreign_keys=[space_id],
        primaryjoin="Space.id == ModelRepositoryModel.space_id",
    )


class ModelRepoVersionModel(Base):
    """
    模型仓库版本表
    """

    __tablename__ = "t_mrs_model_repo_version"
    model_repo_id = Column(String(36), nullable=False, default="", comment="模型仓库id")
    model_version = Column(
        String(64, collation="utf8mb4_bin"), default="1.0", nullable=False, index=True, comment="模型版本"
    )
    model_source = Column(
        String(64), nullable=False, default=ModelSourceTypeEnum.Local, comment="模型来源 ModelSourceTypeEnum"
    )
    ai_framework_id = Column(String(64), nullable=False, default="", comment="模型框架id")
    ai_framework_type = Column(String(64), nullable=False, default="", comment="模型框架类型")
    model_net = Column(String(64), nullable=False, default="", comment="模型网络")
    train_task_id = Column(String(36), nullable=True, default="", comment="训练任务id")
    model_file_type = Column(String(36), nullable=True, default="", comment="模型文件类型")
    model_upload_path = Column(String(256), nullable=True, default="", comment="上传模型文件路径")
    tag_upload_path = Column(String(256), nullable=True, default="", comment="上传标签文件路径")
    setting_upload_path = Column(String(256), nullable=True, default="", comment="上传配置文件路径")
    model_ver_path = Column(String(256), nullable=False, default="", comment="版本存储根路径")
    user_id = Column(String(255), nullable=False, default="", comment="用户id")
    username = Column(String(45), nullable=False, default="", comment="用户")
    desc = Column(String(512), nullable=False, default="", comment="描述")

    predict_resource = Column(String(512), nullable=False, default="", comment="推理服务资源设置")
    predict_status = Column(String(64), nullable=False, default="", comment="推理服务状态")

    model_precision = Column(DOUBLE, nullable=True, comment="模型精确率")
    model_accuracy = Column(DOUBLE, nullable=True, comment="模型准确率")

    mode_repo = relationship(
        "ModelRepositoryModel",
        foreign_keys=[model_repo_id],
        primaryjoin="ModelRepositoryModel.id == ModelRepoVersionModel.model_repo_id",
    )


# class ModelRepositoryModel(Base):
#     """
#     模型仓库表
#     """

#     __tablename__ = "model_repository"
#     id = Column(String(255), primary_key=True, nullable=False, default=lambda: str(uuid4()), comment="主键")
#     space_id = Column(String(36), nullable=False, comment="租户id")
#     model_name = Column(String(64), nullable=False, comment="模型名称")
#     model_type = Column(String(64), nullable=False, comment="模型类型")
#     model_source = Column(String(64), nullable=False, comment="模型来源 ModelSourceTypeEnum")
#     space = relationship(
#         "Space",
#         foreign_keys=[space_id],
#         primaryjoin="Space.id == ModelRepositoryModel.space_id",
#     )
#     algorithm_workbench = relationship(
#         "AlgorithmWorkbenchModel",
#         foreign_keys=[id],
#         primaryjoin="ModelRepositoryModel.id == AlgorithmWorkbenchModel.algorithm_id",
#     )


# class ModelRepoVersionModel(Base):
#     """
#     模式仓库版本表
#     """

#     __tablename__ = "model_repository_version"
#     model_repo_id = Column(String(36), nullable=False, comment="模型仓库id")
#     model_version = Column(String(64), default="1.0", nullable=False, comment="模型版本")
#     ai_framework = Column(String(64), nullable=False, comment="模型框架")
#     ai_algorithm = Column(String(64), nullable=False, comment="模型算法")
#     train_task_id = Column(String(36), nullable=True, comment="训练任务id")
#     import_path = Column(String(256), nullable=True, comment="本地导入路径")
#     path = Column(String(256), nullable=False, comment="当前版本根路径")
#     model_path = Column(String(256), nullable=False, comment="模型路径")
#     code_path = Column(String(256), nullable=True, comment="代码路径")
#     dataset_id = Column(String(36), nullable=True, comment="数据集id")
#     model_precision = Column(DOUBLE, nullable=True, comment="模型精确率")
#     model_accuracy = Column(DOUBLE, nullable=True, comment="模型准确率")
#     mode_repo = relationship(
#         "ModelRepositoryModel",
#         foreign_keys=[model_repo_id],
#         primaryjoin="ModelRepositoryModel.id == ModelRepoVersionModel.model_repo_id",
#     )


class ModelCompressVersionModel(Base):
    """
    模型压缩版本表
    """

    __tablename__ = "model_compress_version"
    model_repo_id = Column(String(36), nullable=False, comment="模型仓库记录id")
    compress_version = Column(String(64), default="1.0", nullable=False, comment="模型压缩版本")
    ai_framework = Column(String(64), nullable=False, comment="模型框架")
    ai_algorithm = Column(String(64), nullable=False, comment="模型算法")
    strategy = Column(String(64), default="1.0", nullable=False, comment="模型压缩策略 CompressStrategyEnum")
    comparess_source = Column(String(64), default="1.0", nullable=False, comment="压缩模型来源 CompressSourceTypeEnum")
    parent_version = Column(String(64), default="1.0", nullable=False, comment="压缩来源版本")
    parent_version_id = Column(String(36), default="1.0", nullable=False, comment="压缩来源版本记录id")
    model_path = Column(String(256), nullable=False, comment="模型路径")
    code_path = Column(String(256), nullable=True, comment="代码路径")
    result_path = Column(String(256), nullable=True, comment="压缩结果路径")
    dataset_id = Column(String(36), nullable=True, comment="数据集id")
    compress_parameter = Column(JSON, nullable=True, comment="压缩参数")
    resource = Column(JSON, nullable=True, comment="压缩训练任务")
    run_command = Column(String(1024), nullable=True, comment="启动命令")
    status = Column(String(32), default=CompressTaskStatus.Creating, comment="压缩版本状态")
    code_from = Column(String(64), default=CompressVerCodeFrom.ParentVer, comment="压缩代码来源")
    space_id = Column(String(64), comment="项目组id")
    namespace = Column(String(64), comment="缓存一个namespace用于任务状态查询")
    model_precision = Column(DOUBLE, nullable=True, comment="模型精确率")
    model_accuracy = Column(DOUBLE, nullable=True, comment="模型准确率")
    model_compression = Column(DOUBLE, nullable=True, comment="模型压缩率")
    start_time = Column(DATETIME, nullable=True, comment="开始时间")
    end_time = Column(DATETIME, nullable=True, comment="结束时间")

    model_repo = relationship(
        "ModelRepositoryModel",
        foreign_keys=[model_repo_id],
        primaryjoin="ModelRepositoryModel.id == ModelCompressVersionModel.model_repo_id",
    )


class ModelPredictServingModel(Base):
    """
    模型推理任务表
    """

    __tablename__ = "t_mrs_model_predict_serving"
    # project_id 必须唯一，删除时做物理删除
    project_id = Column(String(36), nullable=False, default="", unique=True, comment="推理服务关联id")
    project_type = Column(String(36), nullable=False, default=ModelPredictProjectType.Predict, comment="推理任务类型")
    name = Column(String(128), nullable=False, default="", comment="推理服务名称")
    space_id = Column(String(64), comment="项目组id")
    model_version_id = Column(String(36), nullable=False, comment="模型仓库版本id")
    predict_framework = Column(String(36), nullable=False, default=ModelPredictType.TritonAMD64, comment="推理框架")
    container_resource_json = Column(JSON, nullable=True, default={}, comment="容器资源配置")
    predict_path = Column(String(512), default="", nullable=False, comment="模型推理工作目录")
    setting = Column(JSON, nullable=True, default={}, comment="推理服务配置")
    user_id = Column(String(255), nullable=False, default="", comment="用户id")
    username = Column(String(512), default="", nullable=False, comment="用户名")

    model_repo = relationship(
        "ModelRepoVersionModel",
        foreign_keys=[model_version_id],
        primaryjoin="ModelPredictServingModel.model_version_id == ModelRepoVersionModel.id",
    )
