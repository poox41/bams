# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: models.py
@Software: PyCharm
@Time    : 2022/2/10 1:36 下午
"""
from sqlalchemy import Column, String, JSON
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.utils.enums import EnumType


class ProjectType(EnumType):
    """项目类型"""

    NoteBook = ("notebook", "notebook")
    Visualization = ("visualization", "可视化开发")
    Task = ("task", "任务式开发")


class WorkbenchTypeEnum(EnumType):
    """
    模型来源：只能小写、数字、- 命名（遵循k8s命名规范）
    """

    ModelRepo = ("modelrepo", "模型压缩")
    Algorithm = ("algorithm", "算法")


class AlgorithmProject(Base):
    __tablename__ = "t_mds_algorithm"
    space_id = Column(String(255), nullable=False, comment="租户id", default="")
    name = Column(String(255, collation="utf8mb4_bin"), nullable=False, comment="算法开发项目名称", default="")
    description = Column(String(255), nullable=False, comment="描述", default="")
    project_type = Column(String(255), nullable=False, comment="项目类型", default="")
    framework_id = Column(String(255), nullable=False, comment="AI框架id", default="")
    template_id = Column(String(255), nullable=False, comment="代码模板id", default="")
    dataset_id = Column(String(255), nullable=False, comment="数据集id", default="")
    code_dir = Column(String(255), nullable=False, comment="任务式开发代码关联目录", default="")
    user_id = Column(String(255), nullable=False, comment="用户id", default="")
    username = Column(String(255), nullable=False, comment="用户名称", default="")
    framework = relationship(
        "Frameworks",
        foreign_keys=[framework_id],
        primaryjoin="AlgorithmProject.framework_id == Frameworks.id",
    )


class AlgorithmVersion(Base):
    __tablename__ = "t_mds_algorithm_version"
    space_id = Column(String(255), nullable=False, comment="租户id", default="")

    algorithm_id = Column(String(255), nullable=False, comment="算法项目id", default="")
    name = Column(String(255, collation="utf8mb4_bin"), nullable=False, comment="算法版本名称", default="")
    status = Column(String(255), nullable=False, comment="版本状态", default="")
    code_dir = Column(String(255), nullable=False, comment="算法版本发布目录", default="")
    user_id = Column(String(255), nullable=False, comment="用户id", default="")
    username = Column(String(255), nullable=False, comment="用户名", default="")
    description = Column(String(255), nullable=False, comment="描述", default="")


class WorkBench(Base):
    __tablename__ = "t_mds_workbench"
    space_id = Column(String(255), nullable=False, comment="租户id", default="")
    project_id = Column(String(255), nullable=False, comment="工作台项目id", default="")
    framework_id = Column(String(255), nullable=False, comment="AI框架id", default="")
    workbench_type = Column(String(255), nullable=False, comment="工作台类型", default="")
    dataset_id = Column(String(255), nullable=False, comment="数据集id", default="")
    code_path = Column(String(255), nullable=False, comment="代码真实路径", default="")
    result_path = Column(String(255), nullable=False, comment="输出真实路径", default="")
    dataset_path = Column(String(255), nullable=False, comment="代码真实路径", default="")
    container_code_path = Column(String(255), nullable=False, comment="数据在工作台路径", default="")
    container_dataset_path = Column(String(255), nullable=False, comment="代码在工作台路径", default="")
    container_result_path = Column(String(255), nullable=False, comment="输出在工作台路径", default="")
    jupyter_url = Column(String(255), nullable=False, comment="jupyter路由", default="")
    container_resource_json = Column(JSON, nullable=True, comment="容器资源配置")
    template_id = Column(String(255), nullable=False, comment="代码模板id", default="")
    user_id = Column(String(255), nullable=False, comment="用户id", default="")
    username = Column(String(255), nullable=False, comment="用户名", default="")
