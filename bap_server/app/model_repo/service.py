import datetime
import logging
import os
import time

from uuid import uuid4

from dateutil.relativedelta import relativedelta
from flask_babel import lazy_gettext as gettext
from sqlalchemy import func, extract

from app.datasets.service import get_dataset
from app.k8s_client.k8s_client import get_pod_log
from app.model_repo.predict import get_predict_server_by_project_id
from app.space.models import Space
from app.utils import file_storage
from app.model_repo.ai_framework import create_model_repo_svc
from app.model_repo.model_compress import (
    check_compress_algorithm,
    create_compress_job,
    delete_compress_job,
    delete_compress_result_path,
    list_job_pod,
)
from app.model_repo.model_workbench import delete_model_repo_workbench

from app.model_repo.models import (
    CompressSourceTypeEnum,
    CompressTaskStatus,
    CompressVerCodeFrom,
    ModelCompressVersionModel,
    ModelRepoVersionModel,
    ModelRepoWSEnum,
    ModelRepositoryModel,
    ModelSourceTypeEnum,
    ModelSuffix,
)
from flask import g
from app.config.common import config
from app.model_repo.schema import ModelCompressVersionSchema
from app.model_repo.utils import (
    find_model,
    get_compress_version_by_id_or_ver,
    get_model_version_by_id_or_ver,
    get_workspace_path,
    list_model_version_by_repo_id_or_name,
)
from app.space.space import get_space_by_id
from app.storage.database import sqlalchemy_session, sqlalchemy_query
from app.utils.api_exception import BadRequestException, ConflictException, InternalServerError, NotFoundException
from app.utils.common import PaginationHandler, CustomizePaginationHandler
from app.blob.service import gen_download_file_url
from flask import g
from app.config.common import config
from app.model_repo.models import ModelRepoVersionModel, ModelSourceTypeEnum

LOG = logging.getLogger(__name__)


def list_model_repo_record(space_id, search_name=None, search_model_type=None) -> CustomizePaginationHandler:
    with sqlalchemy_session() as session:
        q = session.query(ModelRepositoryModel).filter(ModelRepositoryModel.space_id == space_id)
        version_total_q = (
            session.query(ModelRepositoryModel)
            .join(ModelRepoVersionModel, ModelRepositoryModel.id == ModelRepoVersionModel.model_repo_id)
            .filter(ModelRepositoryModel.space_id == space_id)
        )
        if search_name:
            q = q.filter(ModelRepositoryModel.model_name.ilike("%{}%".format(search_name.replace("%", "\%"))))
            version_total_q = version_total_q.filter(
                ModelRepositoryModel.model_name.ilike("%{}%".format(search_name.replace("%", "\%")))
            )
        if search_model_type:
            q = q.filter(ModelRepositoryModel.model_type == search_model_type)
            version_total_q = version_total_q.filter(ModelRepositoryModel.model_type == search_model_type)
        q = q.order_by(ModelRepositoryModel.created_at.desc())

        p = CustomizePaginationHandler(q)

        # 找出模型版本的的个数
        for i in p.data:
            count = session.query(ModelRepoVersionModel).filter(ModelRepoVersionModel.model_repo_id == i.id).count()
            setattr(i, "version_count", count)

        version_total_count = version_total_q.filter(
            ModelRepositoryModel.deleted == 0, ModelRepoVersionModel.deleted == 0
        ).count()
        setattr(p, "version_total_count", version_total_count)
    return p


def list_all_model_repo_record(space_id):
    """列出所有模型仓库记录，供下拉列表使用"""
    with sqlalchemy_session() as session:
        q = (
            session.query(ModelRepositoryModel)
            .filter(ModelRepositoryModel.space_id == space_id)
            .order_by(ModelRepositoryModel.created_at.desc())
            .all()
        )
    return q


def list_model_repo_version_record(repo_id, search_name=None) -> PaginationHandler:
    with sqlalchemy_session() as session:
        q = session.query(ModelRepoVersionModel).filter(ModelRepoVersionModel.model_repo_id == repo_id)
        if search_name:
            q = q.filter(ModelRepoVersionModel.model_version.ilike("%{}%".format(search_name.replace("%", "\%"))))
        q = q.order_by(ModelRepoVersionModel.created_at.desc())

        p = PaginationHandler(q)
    return p


def get_model_repo_version_detail(repo: ModelRepositoryModel, version_id: str):
    """
    获取模型仓库指定版本详情
    """
    with sqlalchemy_session() as session:
        q = (
            session.query(ModelRepoVersionModel)
            .filter(ModelRepoVersionModel.model_repo_id == repo.id, ModelRepoVersionModel.id == version_id)
            .first()
        )
        if not q:
            raise NotFoundException(gettext("repo {} not found version id {}").format(repo.model_name, version_id))

        q.model_name = repo.model_name
        q.model_type = repo.model_type

    if q.model_upload_path:
        setattr(q, "model_upload_url", gen_download_file_url(q.model_upload_path))
    if q.tag_upload_path:
        setattr(q, "tag_upload_url", gen_download_file_url(q.tag_upload_path))
    if q.setting_upload_path:
        setattr(q, "setting_upload_url", gen_download_file_url(q.setting_upload_path))

    # 增加模型类型
    setattr(q, "model_type", repo.model_type)

    # 获取推理服务
    predict = get_predict_server_by_project_id(repo.space_id, q.id)
    setattr(q, "predict_server_id", predict.id if predict else "")
    setattr(q, "predict_status", predict.status if predict else "")
    return q


def delete_model_repo(repo: ModelRepositoryModel):
    """删除模型记录"""
    with sqlalchemy_session() as session:
        vers = session.query(ModelRepoVersionModel).filter(ModelRepoVersionModel.model_repo_id == repo.id).all()
        # 检查是否存在运行中的推理服务
        if vers:
            raise InternalServerError(gettext("current model repo has version"))
        repo_workspace = get_workspace_path(repo.id, None, ModelRepoWSEnum.ModelRepo)
        file_storage.delete(repo_workspace, ignore_errors=True)
        repo.delete()


def get_model_version_labels_content(ver: ModelRepoVersionModel):
    """获取模型版本的标签文件"""
    with file_storage.read(ver.tag_upload_path) as f:
        return f.read().strip("\n").split("\n")


def get_model_version_setting_content(ver: ModelRepoVersionModel):
    """获取模型版本的标签文件"""
    with file_storage.read(ver.setting_upload_path) as f:
        return f.read().strip("\n")


# 模型压缩


def list_model_compress_version(repo: ModelRepositoryModel, is_paginate=True):
    """
    列出模型仓库指定记录的所有压缩版本
    """
    with sqlalchemy_session() as session:
        repo = (
            session.query(ModelCompressVersionModel)
            .filter(ModelCompressVersionModel.model_repo_id == repo.id)
            .order_by(ModelCompressVersionModel.created_at.desc())
        )
        if is_paginate:
            p = PaginationHandler(repo)
            inject_compress_data(p.data)
            return p
        else:
            data = repo.all()
            return inject_compress_data(data)


def inject_compress_data(data):
    for i in data:
        if i.start_time:
            i.running_time = ((i.end_time if i.end_time else datetime.datetime.now()) - i.start_time).seconds
        else:
            i.running_time = None
    return data


def create_model_compress_version(
    repo: ModelRepositoryModel, compress_ver: ModelCompressVersionModel, sc: ModelCompressVersionSchema
):
    """
    创建模型压缩版本
    """
    # 获取压缩目标模型, 从中提取依赖路径和参数
    if sc["comparess_source"] == CompressSourceTypeEnum.CompressVer:
        ver = get_compress_version_by_id_or_ver(repo.id, sc["parent_version_id"], sc["parent_version"])
        compress_ver.model_path = ver.result_path
    elif sc["comparess_source"] == CompressSourceTypeEnum.ModelVer:
        ver = get_model_version_by_id_or_ver(repo.id, sc["parent_version_id"], sc["parent_version"])
        compress_ver.model_path = ver.model_path
    else:
        raise BadRequestException(gettext("bad param: comparess_source"))

    compress_ver.ai_framework = ver.ai_framework
    compress_ver.ai_algorithm = ver.ai_algorithm
    compress_ver.dataset_id = ver.dataset_id

    check_compress_algorithm(compress_ver.ai_algorithm)

    space = get_space_by_id(repo.space_id)
    version_workspace = get_workspace_path(
        space.name, repo.model_name, compress_ver.compress_version, ModelRepoWSEnum.CompressVer
    )
    os.makedirs(version_workspace)

    try:
        # 复制模型到工作区, 名称为model.[ModelSuffix]
        model_workspace = get_workspace_path(
            space.name, repo.model_name, compress_ver.compress_version, ModelRepoWSEnum.CompressVerModel
        )
        os.makedirs(model_workspace)
        src_file = find_model(ver.model_path)
        dst_file = os.path.join(model_workspace, os.path.basename(src_file))
        file_storage.copy(src_file, dst_file)

        # 复制代码到工作区
        code_workspace = get_workspace_path(
            space.name, repo.model_name, compress_ver.compress_version, ModelRepoWSEnum.CompressVerCode
        )
        if compress_ver.code_from == CompressVerCodeFrom.ParentVer:
            code_path = ver.code_path
        elif compress_ver.code_from == CompressVerCodeFrom.WorkBench:
            # 代码来源工作台，则使用工作台代码
            code_path = get_workspace_path(space.name, repo.model_name, "", ModelRepoWSEnum.ModelWorkbenchCode)
        file_storage.copy_dir(code_path, code_workspace)
        compress_ver.code_path = code_path
        # 创建result
        result_workspace = get_workspace_path(
            space.name, repo.model_name, compress_ver.compress_version, ModelRepoWSEnum.CompressVerRes
        )
        os.makedirs(result_workspace)
        compress_ver.result_path = result_workspace

        compress_ver.id = str(uuid4())
        dataset = get_dataset(space.id, compress_ver.dataset_id)
        with sqlalchemy_session() as session:
            # 发起压缩任务
            create_compress_job(space.name, compress_ver, dataset.file_path)
            compress_ver.space_id = space.id
            compress_ver.namespace = space.name
            compress_ver.start_time = datetime.datetime.now().astimezone()
            session.add(compress_ver)
    except Exception as e:
        # 清理目录
        file_storage.delete(version_workspace)
        raise e
    return {}


def update_compress_version_status(ver: ModelCompressVersionModel, action):
    """修改压缩任务版本的状态

    Args:
        repo (ModelRepositoryModel): [description]
        version ([type]): [description]
        status ([type]): [description]
    """
    if action == "run":
        if ver.status != CompressTaskStatus.Ready:
            raise BadRequestException(gettext("compress task status is support action {}").format(action))
        delete_compress_result_path(ver)
        dataset = get_dataset(ver.space_id, ver.dataset_id)
        create_compress_job(ver.namespace, ver, dataset.file_path)
        ver.status = CompressTaskStatus.Creating
        ver.model_accuracy = None
        ver.model_compression = None
        ver.model_precision = None
        ver.start_time = datetime.datetime.now().astimezone()
        ver.end_time = None
    elif action == "stop":
        if ver.status not in [
            CompressTaskStatus.Creating,
            CompressTaskStatus.Pending,
            CompressTaskStatus.Running,
            CompressTaskStatus.Insufficient,
        ]:
            raise BadRequestException(gettext("compress task status is support action {}").format(action))
        delete_compress_job(ver.namespace, ver)
        ver.status = CompressTaskStatus.Stopping
        ver.model_accuracy = None
        ver.model_compression = None
        ver.model_precision = None
        ver.end_time = datetime.datetime.now().astimezone()
    else:
        raise BadRequestException(gettext("not found action {}").format(action))


def delete_model_compress_version(repo: ModelRepositoryModel, version):
    """
    删除模型仓库指定记录的压缩版本
    """
    with sqlalchemy_session() as session:
        q = (
            session.query(ModelCompressVersionModel)
            .filter(
                ModelCompressVersionModel.model_repo_id == repo.id,
                ModelCompressVersionModel.compress_version == version,
            )
            .first()
        )
        if not q:
            raise NotFoundException(gettext("not found model compress version"))
        # 检查模型版本是否被模型压缩引用
        if (
            session.query(ModelCompressVersionModel)
            .filter(
                ModelCompressVersionModel.comparess_source == CompressSourceTypeEnum.CompressVer,
                ModelCompressVersionModel.parent_version_id == q.id,
            )
            .first()
        ):
            raise BadRequestException(gettext("this compress version has been used by other model compress"))
        q.delete()

    # 处理工作区
    space = get_space_by_id(repo.space_id)
    version_workspace = get_workspace_path(space.name, repo.model_name, version, ModelRepoWSEnum.CompressVer)
    file_storage.delete(version_workspace)
    # 删除底层
    delete_compress_job(q.namespace, q)
    return {}, 200


def get_compress_task_pod(repo: ModelRepositoryModel, version):
    compressVer = get_compress_version_by_id_or_ver(repo.id, ver=version)
    pods = list_job_pod(compressVer.namespace, compressVer.id)
    container_list = []
    for pod in pods:
        for container in pod.spec.containers:
            container_list.append({"pod_name": pod.metadata.name, "container_name": container.name})
    return container_list, 200


def get_compress_task_containerLog(namespace, pod_name, container_name):
    container_log = get_pod_log(namespace=namespace, pod_name=pod_name, container_name=container_name, log_count=10000)
    return {"log": container_log, "container_name": container_name}


def stat_model_repo_version_record(space_id, repo_id, search_name=None, begin_time=None, end_time=None):
    with sqlalchemy_session() as session:
        q = (
            session.query(
                extract("year", func.from_unixtime(ModelRepoVersionModel.created_at)).label("year"),
                extract("month", func.from_unixtime(ModelRepoVersionModel.created_at)).label("month"),
                func.count(ModelRepoVersionModel.model_repo_id).label("count"),
            )
            .join(ModelRepositoryModel, ModelRepositoryModel.id == ModelRepoVersionModel.model_repo_id)
            .filter(ModelRepositoryModel.space_id == space_id)
        )

        if repo_id:
            q = q.filter(ModelRepoVersionModel.model_repo_id == repo_id, ModelRepositoryModel.deleted == 0)
        if search_name:
            q = q.filter(ModelRepoVersionModel.model_version.ilike("%{}%".format(search_name.replace("%", "\%"))))
        if begin_time:
            begin_stamp = time.mktime(time.strptime(begin_time, "%Y-%m"))
            q = q.filter(ModelRepoVersionModel.created_at >= begin_stamp)
        if end_time:
            # 为了使查询结果包含 end_time 对应的月份，这里加上一个月
            end_stamp = datetime.datetime.timestamp(
                datetime.datetime.strptime(end_time, "%Y-%m") + relativedelta(months=1)
            )
            q = q.filter(ModelRepoVersionModel.created_at < end_stamp)
        results = q.group_by(
            "year",
            "month",
        ).all()

    records_map = {f"{result.year}-{f'{result.month:02d}'}": result.count for result in results}
    if not records_map:
        return []

    begin_date = datetime.datetime(year=results[0].year, month=results[0].month, day=1)
    end_date = datetime.datetime(year=results[-1].year, month=results[-1].month, day=1) + relativedelta(months=1)
    if begin_time:
        begin_date = datetime.datetime.strptime(begin_time, "%Y-%m")
    if end_time:
        end_date = datetime.datetime.strptime(end_time, "%Y-%m") + relativedelta(months=1)

    records = []
    while begin_date < end_date:
        stamp = begin_date.strftime("%Y-%m")
        records.append(
            {
                "year": begin_date.year,
                "month": begin_date.month,
                "date": stamp,
                "count": records_map.get(stamp, 0),  # 当月不存在数量用0填充
            }
        )
        begin_date = begin_date + relativedelta(months=1)
    return records


def stat_model_repo_day_version_record(organization_id=None, space_id=None, day=None):
    with sqlalchemy_session() as session:
        q = (
            session.query(
                ModelRepositoryModel.model_name,
            )
            .join(ModelRepoVersionModel, ModelRepositoryModel.id == ModelRepoVersionModel.model_repo_id)
            .filter(ModelRepoVersionModel.deleted == 0)
        )

        if organization_id:
            q = q.join(Space, Space.id == ModelRepositoryModel.space_id).filter(
                Space.organization_id == organization_id, Space.deleted == 0
            )
        if space_id:
            q = q.filter(ModelRepositoryModel.space_id == space_id)

        day_time = datetime.datetime.strptime(day, "%Y-%m-%d")

        if day:
            q = q.filter(extract("year", func.from_unixtime(ModelRepoVersionModel.created_at)) == day_time.year)
            q = q.filter(extract("month", func.from_unixtime(ModelRepoVersionModel.created_at)) == day_time.month)
            q = q.filter(extract("day", func.from_unixtime(ModelRepoVersionModel.created_at)) == day_time.day)

        return {
            "day": day,
            "number": q.count(),
        }
