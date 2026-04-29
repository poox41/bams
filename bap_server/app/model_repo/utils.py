import logging
import os
from typing import List
from uuid import uuid4
from app.model_repo.models import (
    ModelCompressVersionModel,
    ModelRepoVersionModel,
    ModelRepoWSEnum,
    ModelRepositoryModel,
    ModelSuffix,
)
from flask_babel import lazy_gettext as gettext
from app.config.common import config
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, NotFoundException


ModelRepoVerDir = "version"
ModelCompressVerDir = "compress"
ModelRepoModelDir = "model"
ModelRepoCodeDir = "code"
ModelRepoResDir = "result"
ModelRepoWorkbenchDir = "workbench"

LOG = logging.getLogger(__name__)


def get_model_repo_by_id_or_name(space_id, repo_id=None, repo_name=None) -> ModelRepositoryModel:
    if not repo_id and not repo_name:
        raise BadRequestException("need repo_id or repo_name")
    with sqlalchemy_session() as session:
        q = session.query(ModelRepositoryModel).filter(ModelRepositoryModel.space_id == space_id)
        if repo_id:
            q = q.filter(ModelRepositoryModel.id == repo_id)
        if repo_name:
            q = q.filter(ModelRepositoryModel.model_name == repo_name)
        q = q.first()
        if not q:
            raise NotFoundException(gettext("model repo record not found"))
    return q


def get_model_version_by_id_or_ver(repo_id="", ver_id="", ver="") -> ModelRepoVersionModel:
    if not ver_id and not ver:
        raise BadRequestException("need id or version")
    with sqlalchemy_session() as session:
        q = session.query(ModelRepoVersionModel)
        if repo_id:
            q = q.filter(ModelRepoVersionModel.model_repo_id == repo_id)
        if ver_id:
            q = q.filter(ModelRepoVersionModel.id == ver_id)
        if ver:
            q = q.filter(ModelRepoVersionModel.model_version == ver)
        q = q.first()
    if not q:
        LOG.error("can not found model version %s %s %s" % (repo_id, ver_id, ver))
        raise NotFoundException(gettext("can not found model version"))
    return q


def get_compress_version_by_id_or_ver(repo_id="", ver_id="", ver="") -> ModelCompressVersionModel:
    """
    通过仓库记录id和版本id获取模型压缩版本
    """
    if not ver_id and not ver:
        raise BadRequestException("need id or version")
    with sqlalchemy_session() as session:
        q = session.query(ModelCompressVersionModel)
        if repo_id:
            q = q.filter(ModelCompressVersionModel.model_repo_id == repo_id)
        if ver_id:
            q = q.filter(ModelCompressVersionModel.id == ver_id)
        if ver:
            q = q.filter(ModelCompressVersionModel.compress_version == ver)
        q = q.first()
    if not q:
        LOG.error("can not found model compress version %s %s %s" % (repo_id, ver_id, ver))
        raise NotFoundException(gettext("can not found model compress version"))
    return q


def list_model_version_by_repo_id_or_name(space_id, repo_id=None, repo_name=None) -> List[ModelRepoVersionModel]:
    if not repo_id and not repo_name:
        raise BadRequestException("need repo_id or repo_name")
    repo = get_model_repo_by_id_or_name(space_id, repo_id, repo_name)
    with sqlalchemy_session() as session:
        q = session.query(ModelRepoVersionModel).filter(ModelRepoVersionModel.model_repo_id == repo.id).all()
    return q


def get_workspace_path(repo_id: str, subpath: str, work_type: ModelRepoWSEnum) -> str:
    """
    统一获取工作区目录
    @param: repo_id: 模型仓库记录
    @param: subpath: 记录id
    @param: work_type: 工作区类型
    """
    # 例如： /nfs/dap/data/goofy/repository/yolov5
    repo_path = file_storage.join(config.MODEL_REPO_PATH, repo_id)

    if work_type == ModelRepoWSEnum.ModelVer:
        return file_storage.join(repo_path, ModelRepoVerDir, subpath)
    elif work_type == ModelRepoWSEnum.ModelVerModel:
        return file_storage.join(repo_path, ModelRepoVerDir, subpath, ModelRepoModelDir)
    elif work_type == ModelRepoWSEnum.ModelVerCode:
        return file_storage.join(repo_path, ModelRepoVerDir, subpath, ModelRepoCodeDir)
    elif work_type == ModelRepoWSEnum.CompressVer:
        return file_storage.join(repo_path, ModelCompressVerDir, subpath)
    elif work_type == ModelRepoWSEnum.CompressVerCode:
        return file_storage.join(repo_path, ModelCompressVerDir, subpath, ModelRepoCodeDir)
    elif work_type == ModelRepoWSEnum.CompressVerModel:
        return file_storage.join(repo_path, ModelCompressVerDir, subpath, ModelRepoModelDir)
    elif work_type == ModelRepoWSEnum.CompressVerRes:
        return file_storage.join(repo_path, ModelCompressVerDir, subpath, ModelRepoResDir)
    elif work_type == ModelRepoWSEnum.ModelWorkbench:
        return file_storage.join(repo_path, ModelRepoWorkbenchDir)
    elif work_type == ModelRepoWSEnum.ModelWorkbenchCode:
        return file_storage.join(repo_path, ModelRepoWorkbenchDir, ModelRepoCodeDir)
    elif work_type == ModelRepoWSEnum.ModelWorkbenchRes:
        return file_storage.join(repo_path, ModelRepoWorkbenchDir, ModelRepoResDir)
    elif work_type == ModelRepoWSEnum.ModelRepo:
        return repo_path
    else:
        raise BadRequestException("not found workspace type")


def find_model(file_path):
    for i in ModelSuffix:
        file = file_storage.join(file_path, f"model.{i}")
        if file_storage.exists(file):
            return file
    raise NotFoundException(gettext("not found model file"))
