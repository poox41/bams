# -*- coding: utf-8 -*-

"""
@Author  :
@FileName: service.py
@Software: PyCharm
@Time    : 2022/2/10 1:37 下午
"""
from asyncio import Task
import logging
from uuid import uuid4

import pystache
from flask import request, g
from flask_babel import gettext

from app.ai_frameworks.service import list_ai_frameworks
from app.algorithm_development.models import AlgorithmProject, WorkBench, AlgorithmVersion, ProjectType
from app.algorithm_development.workbench import get_project_workbench
from app.algorithm_visualize.utils import delete_canvas
from app.blob.service import confirm_frontend_upload_file
from app.config.common import config
from app.storage.database import sqlalchemy_session
from app.template.service import get_template_by_id
from app.utils import file_storage
from app.utils.api_exception import ConflictException, NotFoundException, BadRequestException
from app.utils.common import PaginationHandler

BASE_PATH = config.DATA_STORAGE_PATH
ALGORITHM_WORKBENCH_YAML = config.ALGORITHM_WORKBENCH_YAML
LOG = logging.getLogger(__name__)


def create_algorithm_development_service(algorithm: AlgorithmProject):
    """算法开发创建项目"""
    with sqlalchemy_session() as session:
        if (
            session.query(AlgorithmProject)
            .filter(AlgorithmProject.name == algorithm.name, AlgorithmProject.space_id == algorithm.space_id)
            .first()
        ):
            raise ConflictException(gettext("algorithm name already exists"))
        session.add(algorithm)
        session.flush()
        return algorithm


def list_algorithm_development_service(space_id, name=None, paginated=True, project_type=None):
    """算法开发项目列表"""
    with sqlalchemy_session() as session:
        name = request.args.get("name")
        algorithms = session.query(AlgorithmProject).filter(AlgorithmProject.space_id == space_id)
        if name:
            algorithms = algorithms.filter(AlgorithmProject.name.ilike("%{}%".format(name.replace("%", "\%"))))
        if project_type:
            algorithms = algorithms.filter(AlgorithmProject.project_type == project_type)
        algorithms = algorithms.order_by(AlgorithmProject.created_at.desc())
    fwk = {i.id: i.name for i in list_ai_frameworks()}
    if paginated:
        data = PaginationHandler(algorithms)
        for algorithm in data.data:
            setattr(algorithm, "framework_name", fwk.get(algorithm.framework_id, ""))
    else:
        data = algorithms.all()
        for algorithm in data:
            setattr(algorithm, "framework_name", fwk.get(algorithm.framework_id, ""))

    return data


def create_algorithm_workspace(algorithm: AlgorithmProject):
    """创建算法项目工作区"""
    workspace = file_storage.join(config.ALGORITHM_WORKSPACE_PATH, algorithm.id)
    file_storage.makedirs(workspace, ignore_errors=True)
    return workspace


def preprocesss_create_algorithm_task_project(algorithm: AlgorithmProject, upload_id):
    """创建任务时开发项目前置处理"""
    workspace = create_algorithm_workspace(algorithm)
    code_dir = file_storage.join(workspace, "code")
    # 创建代码目录
    file_storage.makedirs(code_dir)
    # 确认前端上传文件
    file_obj = confirm_frontend_upload_file(upload_id, code_dir)
    # 解压文件
    zip_file = file_obj.file_path
    file_storage.unpack(zip_file, code_dir)
    file_storage.delete(zip_file, is_file=True)
    algorithm.code_dir = file_storage.path_release(code_dir)


def update_algorithm_development(algorithm: AlgorithmProject):
    """更新算法开发项目"""
    with sqlalchemy_session() as session:
        session.add(algorithm)
        session.flush()
    return algorithm


def delete_algorithm_development(algorithm: AlgorithmProject):
    """删除算法开发项目"""
    with sqlalchemy_session() as session:
        if not algorithm:
            raise NotFoundException(gettext("algorithm does not exists"))
        # 检查工作台状态
        if get_project_workbench(algorithm.id):
            raise ConflictException(gettext("algorithm project has workbench task"))
        # 删除所有的算法项目的工作区
        workspace = file_storage.join(config.ALGORITHM_WORKSPACE_PATH, algorithm.id)
        file_storage.delete(workspace, ignore_errors=True)

        # 删除临时目录
        file_storage.delete(file_storage.join(config.TEMP_IMG_DIR, algorithm.id), ignore_errors=True)
        algorithm.delete()

        if algorithm.project_type == ProjectType.Visualization:
            # 如果是可视化项目, 需要删除最新画布
            delete_canvas(algorithm_id=algorithm.id)
        return {}, 200


def get_algorithm_development(algorithm_id, space_id=None):
    with sqlalchemy_session() as session:
        ai = session.query(AlgorithmProject).filter(AlgorithmProject.id == algorithm_id)
        if space_id:
            ai = ai.filter(AlgorithmProject.space_id == space_id)
        ai = ai.first()
        if not ai:
            raise NotFoundException(gettext("not found algorithm project"))
        return ai


def create_precode_dir(workbench_code_path, template_id):
    """通过模版id初始化工作台代码"""
    tm = get_template_by_id(template_id)
    file_storage.copy_dir(tm.path, workbench_code_path)


def release_workbench_to_version(space_id, algorithm_id, version_tag, description):

    ai = get_algorithm_development(algorithm_id, space_id=space_id)
    with sqlalchemy_session() as session:
        if (
            session.query(AlgorithmVersion)
            .filter(AlgorithmVersion.algorithm_id == ai.id, AlgorithmVersion.name == version_tag)
            .first()
        ):
            raise ConflictException(gettext("algorithm version {} exists").format(version_tag))

        release_version = AlgorithmVersion(
            id=str(uuid4()),
            space_id=space_id,
            user_id=g.user.id,
            username=g.user.username,
            algorithm_id=ai.id,
            name=version_tag,
            description=description,
        )

        workbench = session.query(WorkBench).filter(WorkBench.project_id == algorithm_id).first()
        if not workbench:
            raise BadRequestException(gettext("workbench status is not RUNNING"))
        code_path = workbench.code_path
        # 创建算法版本目录
        release_path = file_storage.join(config.ALGORITHM_WORKSPACE_PATH, ai.id, "release", release_version.id)

        file_storage.copy_dir(code_path, release_path)
        release_version.code_dir = file_storage.path_release(release_path)
        session.add(release_version)


def list_algorithm_development_version(space_id, algorithm_id, name=None, paginated=True):
    with sqlalchemy_session() as session:
        algorithm_versions = session.query(AlgorithmVersion).filter(AlgorithmVersion.algorithm_id == algorithm_id)

        if name:
            algorithm_versions = algorithm_versions.filter(
                AlgorithmVersion.name.ilike("%{}%".format(name.replace("%", "\%")))
            )

        algorithm_versions = algorithm_versions.order_by(AlgorithmVersion.created_at.desc())
        if paginated:
            data = PaginationHandler(algorithm_versions)
        else:
            data = algorithm_versions.all()
        return data


def get_algorithm_version_by_id(algorithm_id, version_id, space_id=None):
    algorithm = get_algorithm_development(algorithm_id)
    with sqlalchemy_session() as session:
        algorithm_versions = session.query(AlgorithmVersion).filter(
            AlgorithmVersion.algorithm_id == algorithm.id, AlgorithmVersion.id == version_id
        )
        if space_id:
            algorithm_versions = algorithm_versions.filter(AlgorithmVersion.space_id == space_id)
        algorithm_versions = algorithm_versions.first()
        if not algorithm_versions:
            raise NotFoundException(gettext("algorithm relsease version {} not found").format(version_id))
        return algorithm_versions
