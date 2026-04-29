import logging

from flask_babel import lazy_gettext as gettext
from app.model_repo.models import ModelRepoVersionModel
from app.ai_frameworks.models import Frameworks
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import BadRequestException

LOG = logging.getLogger(__name__)


def get_model_repository_version(space_id, model_repo_id):
    """获取模型最初版本配置信息"""
    with sqlalchemy_session() as session:

        model_repo = (
            session.query(ModelRepoVersionModel)
            .filter(ModelRepoVersionModel.model_repo_id == model_repo_id, ModelRepoVersionModel.model_version == "1.0")
            .first()
        )
        if not model_repo:
            raise BadRequestException(gettext("model repo version {} not found").format(model_repo_id))
    return model_repo


def get_framework_by_name(framework_name):
    """获取框架信息"""
    with sqlalchemy_session() as session:

        framework = session.query(Frameworks).filter(Frameworks.name == framework_name).first()
        if not framework:
            raise BadRequestException(gettext("framework {} not found").format(framework_name))
    return framework


def delete_model_repo_workbench(repo_id):
    return {}, 200
