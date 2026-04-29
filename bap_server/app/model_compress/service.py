#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/17 11:15
"""
import json
import logging
import os
import time
from uuid import uuid4

import pystache
from flask import g
from flask_babel import lazy_gettext as gettext

from app.algorithm_development.workbench import get_project_workbench
from app.config.common import config
from app.datasets.service import get_dataset
from app.k8s_client.k8s_client import create_from_yaml, get_pod_by_label
from app.model_compress.model import (
    ModelCompressProject,
    ModelCompressVersion,
    CompressSourceTypeEnum,
    CompressStrategyEnum,
    CompressTaskStatus,
    CompressTaskType,
)
from app.model_compress.schema import ModelCompressProjectSchema
from app.model_compress.util import (
    get_compress_version_by_id_or_ver,
    check_compress_algorithm,
    get_framework_by_id,
    get_compress_result_json,
    convert_compress_job_data,
)
from app.model_repo.ai_framework import create_model_repo_svc
from app.model_repo.models import (
    ModelRepositoryModel,
    ModelRepoVersionModel,
    ModelSourceTypeEnum,
    PTModelFileTypeEnum,
    ModelRepoWSEnum,
)
from app.model_repo.schema import ModelRepoVersionSchema
from app.model_repo.utils import get_workspace_path
from app.schedule.models import JobModel, JobTypeEnum
from app.scheduler.callback_fun_register import register_callback
from app.scheduler.models import TaskTypeEnum, TaskStatusEnum
from app.scheduler.utils import (
    create_schedule_task,
    delete_schedule_task_status,
    get_schedule_task_status_v2,
    stop_schedule_task_status,
    cancel_schedule_task_status,
)
from app.space.models import Space
from app.space.space import get_space_by_id, get_space
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import NotFoundException, BadRequestException, ConflictException
from app.utils.common import PaginationHandler


def list_model_compress(space_id, name=None, compress_type=None, page=True):
    """
    function: 列出模型压缩项目
    """
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        query = session.query(ModelCompressProject).filter(ModelCompressProject.space_id == space_id)
        if name:
            query = query.filter(ModelCompressProject.name.ilike("%{}%".format(name.replace("%", "\%"))))
        if compress_type:
            query = query.filter(ModelCompressProject.compress_type == compress_type)
        query = query.order_by(ModelCompressProject.created_at.desc())
        if page:
            return PaginationHandler(query)
        return query.all()


def list_model_compress_version(space_id, compress_project_id, status=None, version=None, page=True):
    """
    function: 列出模型压缩版本
    """
    with sqlalchemy_session() as session:
        compress_project = (
            session.query(ModelCompressProject)
            .filter(ModelCompressProject.space_id == space_id)
            .filter(ModelCompressProject.id == compress_project_id)
            .first()
        )
        if not compress_project:
            raise NotFoundException(gettext("model compress not found, id: {}").format(compress_project_id))
        query = session.query(ModelCompressVersion).filter(
            ModelCompressVersion.compress_project_id == compress_project_id
        )
        if status:
            query = query.filter(ModelCompressVersion.status == CompressTaskStatus.Success)
        if version:
            query = query.filter(ModelCompressVersion.compress_version.ilike("%{}%".format(version.replace("%", "\%"))))
        query = query.order_by(ModelCompressVersion.created_at.desc())
        if page:
            records = PaginationHandler(query)
            if records:
                for record in records.data:
                    if record.compress_version == "1.0" and record.compress_source == CompressSourceTypeEnum.ModelVer:
                        setattr(record, "status", CompressTaskStatus.Success)
                    elif compress_project.compress_type == CompressTaskType.Edit:
                        setattr(record, "status", CompressTaskStatus.Success)
                    else:
                        status, msg = get_schedule_task_status_v2(TaskTypeEnum.Compress, record.id)
                        setattr(record, "status", status)
                        if status == TaskStatusEnum.Failed:
                            setattr(record, "train_msg", msg)
            return PaginationHandler(query)
        return query.all()


def get_model_compress_detail(space_id, model_compress_id):
    """
    获取模型压缩详情
    """
    space = get_space_by_id(space_id)
    if not space:
        raise NotFoundException(gettext("space {} not found").format(space_id))
    return get_model_compress(model_compress_id, space_id)


def create_model_compress_project(model_compress: ModelCompressProjectSchema, space_id):
    """
    function: 创建模型压缩项目
    """
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        compress_project = (
            session.query(ModelCompressProject)
            .filter(ModelCompressProject.space_id == space_id)
            .filter(ModelCompressProject.name == model_compress.data["name"])
            .first()
        )
        if compress_project:
            raise BadRequestException(gettext("project name {} exists").format(model_compress.data["name"]))
        model_repo = (
            session.query(ModelRepositoryModel)
            .filter(ModelRepositoryModel.id == model_compress.data["model_repo_id"])
            .first()
        )
        if not model_repo:
            raise NotFoundException(
                gettext("model repo does not exists, id: {}").format(model_compress.data["model_repo_id"])
            )

        model_repo_ver = (
            session.query(ModelRepoVersionModel)
            .filter(ModelRepoVersionModel.id == model_compress.data["model_version_id"])
            .first()
        )
        if not model_repo_ver:
            raise NotFoundException(
                gettext("model repo version does not exists").format(model_compress.data["model_version_id"])
            )
        if model_repo_ver.model_file_type != PTModelFileTypeEnum.Origin:
            raise BadRequestException(gettext("model must be Origin format"))
        user = g.user
        compress_project = ModelCompressProject(
            name=model_compress.data["name"],
            space_id=space_id,
            model_repo_id=model_repo.id,
            model_version_id=model_repo_ver.id,
            dataset_id=model_compress.data["dataset_id"],
            compress_type=model_compress.data["compress_type"],
            user_id=user.id,
            username=user.username,
            source_model_name=model_repo.model_name,
            model_precision=model_repo_ver.model_precision if model_repo_ver.model_precision else 0,
            ai_framework_id=model_repo_ver.ai_framework_id,
        )
        session.add(compress_project)
        session.flush()
        compress_ver = ModelCompressVersion(
            compress_source=CompressSourceTypeEnum.ModelVer,
            compress_project_id=compress_project.id,
            compress_version="1.0",
            parent_version=model_repo_ver.model_version,
            parent_version_id=model_repo_ver.id,
            dataset_id=model_compress.data["dataset_id"],
            space_id=space_id,
            model_precision=model_repo_ver.model_precision if model_repo_ver.model_precision else 0,
            model_accuracy=model_repo_ver.model_accuracy if model_repo_ver.model_accuracy else 0,
            model_path=model_repo_ver.model_upload_path,
            result_path=model_repo_ver.model_ver_path,
            status=CompressTaskStatus.Success,
            strategy="",
        )
        session.add(compress_ver)
        session.flush()
        return ModelCompressProjectSchema().dump(compress_project).data


def create_model_compress_version(model_compress: ModelCompressProject, compress_ver: ModelCompressVersion):
    """
    function: 获取压缩目标模型, 从中提取依赖路径和参数
    """
    # 判断工作台是否为运行中， todo
    parent_ver = get_compress_version_by_id_or_ver(compress_id=model_compress.id, ver_id=compress_ver.parent_version_id)
    with sqlalchemy_session() as session:
        ver = (
            session.query(ModelCompressVersion)
            .filter(ModelCompressVersion.compress_project_id == model_compress.id)
            .filter(ModelCompressVersion.compress_version == compress_ver.compress_version)
            .first()
        )
        if ver:
            raise BadRequestException(
                gettext("model compress version exists, :{}").format(compress_ver.compress_version)
            )
        check_compress_algorithm("yolov5")
        space = get_space_by_id(model_compress.space_id)
        compress_ver.id = str(uuid4())
        version_workspace = f"/workspace/compress/{model_compress.id}/version/{compress_ver.id}"
        if file_storage.exists(version_workspace):
            file_storage.delete(version_workspace)
        file_storage.makedirs(version_workspace, ignore_errors=True)
        try:
            # 复制模型到工作区, 名称为model.[ModelSuffix]
            model_workspace = f"/workspace/compress/{model_compress.id}/version/{compress_ver.id}/model"
            if file_storage.exists(model_workspace):
                file_storage.delete(model_workspace)
            args = compress_ver.compress_parameter
            weights = args["weights"] if "weights" in args else "model.pt"
            file_storage.makedirs(model_workspace, ignore_errors=True)
            if not file_storage.exists(file_storage.join(parent_ver.result_path, weights)):
                raise NotFoundException(gettext("not found model file"))
            file_storage.copy(
                file_storage.join(parent_ver.result_path, weights), file_storage.join(model_workspace, "model.pt")
            )

            # 复制代码到工作区
            code_workspace = f"/workspace/compress/{model_compress.id}/version/{compress_ver.id}/code"
            if file_storage.exists(code_workspace):
                file_storage.delete(code_workspace)
            code_path = file_storage.join(config.COMPRESS_WORKSPACE_PATH, model_compress.id, "code")
            file_storage.copy_dir(code_path + "/" + compress_ver.strategy, code_workspace)

            # 创建result
            result_workspace = f"/workspace/compress/{model_compress.id}/version/{compress_ver.id}/result"
            if file_storage.exists(result_workspace):
                file_storage.delete(result_workspace)
            file_storage.makedirs(result_workspace, ignore_errors=True)

            # 使用选择的dataset
            compress_ver.model_path = file_storage.path_release(model_workspace)
            compress_ver.code_path = file_storage.path_release(code_workspace)
            compress_ver.result_path = file_storage.path_release(result_workspace)
            compress_ver.space_id = model_compress.space_id
            compress_ver.dataset_id = model_compress.dataset_id
            session.add(compress_ver)
            session.commit()

            dataset_id = None
            if compress_ver.compress_parameter and "dataset_id" in compress_ver.compress_parameter:
                dataset_id = compress_ver.compress_parameter["dataset_id"]
            if not dataset_id:
                dataset_id = model_compress.dataset_id
            dataset = get_dataset(space.id, dataset_id)
            data = convert_compress_job_data(
                dataset_file_path=dataset.dataset_file_path,
                model_compress=compress_ver,
                ai_framework_id=model_compress.model_version.ai_framework_id,
            )
            logging.info(data)
            create_schedule_task(
                TaskTypeEnum.Compress, data, model_compress.source_model_name + compress_ver.compress_version
            )
        except Exception as e:
            # 清理目录
            file_storage.delete(version_workspace)
            raise e
        return {}


def create_compress_job(namespace: str, compress_ver: ModelCompressVersion, dataset_path, ai_framework_id: str):
    """
    function: 创建压缩job
    """
    job_file = os.path.join(config.COMPRESS_TOOL_DIR, "yolov5", "config", "job.yaml")
    with open(job_file) as f:
        ps_tempplate_yaml = f.read()

    if compress_ver.resource.get("gpu"):
        resource_gpu = "nvidia.com/gpu" + ": " + compress_ver.resource.get("gpu")
    else:
        resource_gpu = ""

    image = get_framework_by_id(ai_framework_id, compress_ver.resource.get("gpu"))

    data = {
        "REQUEST_CPU": compress_ver.resource.get("cpu"),
        "REQUEST_MEMORY": compress_ver.resource.get("memory") + "Gi",
        "RESOURCE_GPU": resource_gpu,
        "NAMESPACE": namespace,
        "APP_ID": "{}-{}".format("compress", compress_ver.id),
        "JOB_ID": "dap-{}-job".format(compress_ver.id),
        "IMAGE": image,
        "LIMIT_CPU": compress_ver.resource.get("cpu"),
        "LIMIT_MEMORY": compress_ver.resource.get("memory") + "Gi",
        "HOST_CODE_DIR": file_storage.path_hijack(compress_ver.code_path),
        "HOST_MODEL_DIR": file_storage.path_hijack(compress_ver.model_path),
        "HOST_RESULT_DIR": file_storage.path_hijack(compress_ver.result_path),
        "HOST_DATASET_DIR": file_storage.path_hijack(dataset_path),
        "MOUNT_DATASET_DIR": "/workspace/dataset",
    }
    resource_yamls = pystache.render(ps_tempplate_yaml, data)

    with sqlalchemy_session() as session:
        job = JobModel(training_id=compress_ver.id, resource_yamls=resource_yamls, job_type=JobTypeEnum.Compress)
        session.add(job)
        # TODO fixme add result
        create_from_yaml(resource_yamls)
    return resource_yamls


def get_model_compress(compress_id, space_id) -> ModelCompressProject:
    """
    function: 获取模型压缩项目
    """
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        model_compress = session.query(ModelCompressProject).filter(ModelCompressProject.id == compress_id).first()
        if not model_compress:
            raise NotFoundException(gettext("model compress does not exists, id: {}").format(compress_id))
        return model_compress


def delete_model_compress_version(model_compress: ModelCompressProject, version_id):
    """
    function: 删除模型压缩版本
    """
    with sqlalchemy_session() as session:
        compress_version = (
            session.query(ModelCompressVersion)
            .filter(
                ModelCompressVersion.compress_project_id == model_compress.id,
                ModelCompressVersion.id == version_id,
            )
            .first()
        )
        if not compress_version:
            raise NotFoundException(
                gettext("model compress version does not exists, version_id: {}").format(version_id)
            )
    # 删除底层
    delete_schedule_task_status(compress_version.id)
    file_storage.delete(f"/workspace/compress/{model_compress.id}/version/{compress_version.id}", ignore_errors=True)
    compress_version.delete()
    session.add(compress_version)
    return {}, 200


def get_compress_task_pod(model_compress: ModelCompressProject, version_id):
    compress_version = get_compress_version_by_id_or_ver(compress_id=model_compress.id, ver_id=version_id)
    if not compress_version:
        raise NotFoundException(gettext("model compress version does not exists, version_id: {}").format(version_id))
    space_name = get_space(model_compress.space_id).name
    pods = get_pod_by_label("job-name", version_id, namespace=space_name)
    compress_ver_container_list = []
    if pods:
        for pod in pods:
            for container in pod.spec.containers:
                compress_ver_container_list.append({"pod_name": pod.metadata.name, "container_name": container.name})
    if not compress_ver_container_list:
        return [], 200
    return compress_ver_container_list, 200


@register_callback(TaskTypeEnum.Compress, TaskStatusEnum.Success)
def success_task_callback(task_id, task_status):
    """
    训练任务成功回调函数
    """
    # TODO 需要兼容在回调失败的情况
    with sqlalchemy_session() as session:
        compress = session.query(ModelCompressVersion).filter(ModelCompressVersion.id == task_id).first()
        if not compress:
            return
        # 设置g.space
        g.space = get_space_by_id(compress.space_id)
        # 获取模型精确率, 准确率
        compress.model_precision, compress.model_accuracy, compress.model_compression = get_compress_result_json(
            compress.result_path
        )

        # 更新结束时间, 压缩时长
        compress.end_time = str(time.time())
        compress.running_time = int(
            time.time() - float(compress.start_time) if compress.start_time else compress.created_at
        )

        # 更新训练记录状态
        session.add(compress)


@register_callback(TaskTypeEnum.Compress, TaskStatusEnum.Running)
def success_task_callback(task_id, task_status):
    """
    开始训练状态回调
    """
    with sqlalchemy_session() as session:
        compress = get_compress(task_id)
        # TODO 有可能跳过RUNNING阶段，暂时先这么处理，后面调度服务支持
        if not compress.start_time:
            # 更新开始时间
            compress.start_time = str(time.time())
        session.add(compress)


def get_compress(task_id):
    with sqlalchemy_session() as session:
        compress = session.query(ModelCompressVersion).filter(ModelCompressVersion.id == task_id).first()
        if not compress:
            return None
        else:
            return compress


@register_callback(TaskTypeEnum.Compress, TaskStatusEnum.Creating)
def success_task_callback(task_id, task_status):
    """
    开始训练状态回调
    """
    with sqlalchemy_session() as session:
        compress = get_compress(task_id)

        # 更新开始时间
        compress.start_time = str(time.time())
        session.add(compress)


def get_edit_compress_result(space_id, compress_project_id, compress_version, result_path):
    """
    function: 获取压缩结果
    params: space_id
            compress_project_id
            compress_version
            result_path
    return: ModelCompressVersion
    """
    model_compress = get_model_compress(compress_id=compress_project_id, space_id=space_id)
    if not model_compress:
        raise NotFoundException(gettext("model compress project not found, id: {}").format(compress_project_id))

    if model_compress.compress_type != CompressTaskType.Edit:
        raise BadRequestException(
            gettext("model compress project compress type not edit, id: {}").format(compress_project_id)
        )
    with sqlalchemy_session() as session:
        model_compress_ver = (
            session.query(ModelCompressVersion)
            .filter(ModelCompressVersion.compress_project_id == compress_project_id)
            .filter(ModelCompressVersion.compress_version == compress_version)
            .first()
        )
        if model_compress_ver:
            raise BadRequestException(gettext("compress version {} exists").format(compress_version))

        result_true_path = file_storage.join(config.COMPRESS_WORKSPACE_PATH, model_compress.id, "result")
        file_path = file_storage.join(result_true_path, result_path)

        logging.info(f"file path {file_path}")
        if not file_storage.exists(file_path):
            raise NotFoundException(gettext("compress file not found, path: {}").format(result_path))
        logging.info(f"file path {file_storage.path_hijack(file_path)}")
        with file_storage.read(file_path) as f:
            content = json.load(f)

        compress = ModelCompressVersion(
            id=str(uuid4()),
            strategy=CompressStrategyEnum.Custom,
            compress_project_id=compress_project_id,
            model_precision=content.get("precision", 0),
            model_accuracy=content.get("accuracy", 0),
            model_compression=content.get("compression", 0),
            compress_version=compress_version,
            space_id=space_id,
            status=CompressTaskStatus.Success,
        )
        result_dir_name = file_storage.dirname(file_path)
        logging.info(f"result_dir_name:{result_dir_name}")
        version_workspace = f"/workspace/compress/{model_compress.id}/version/{compress.id}"
        if file_storage.exists(version_workspace):
            file_storage.delete(version_workspace)
        file_storage.makedirs(version_workspace, ignore_errors=True)
        # 创建result
        result_workspace = f"/workspace/compress/{model_compress.id}/version/{compress.id}/result"
        if file_storage.exists(result_workspace):
            file_storage.delete(result_workspace)
        # 拷贝结果到版本工作区
        file_storage.copy_dir(result_dir_name, result_workspace)
        compress.result_path = file_storage.path_release(result_workspace)
        session.add(compress)
        session.flush()
    return compress


def model_archived_model_repository(space_id, model_compress_id, version_id, model_version, desc, model_file_type):
    """
    function: 模型归档到模型仓
    """
    space = get_space_by_id(space_id)
    if not space:
        raise NotFoundException(gettext("space {} does not exists").format(space_id))
    model_compress = get_model_compress(model_compress_id, space_id)
    if not model_compress:
        raise NotFoundException(gettext("model compress project not found, id: {}").format(model_compress_id))
    compress_version = get_compress_version_by_id_or_ver(compress_id=model_compress_id, ver_id=version_id)
    model_repo_version = model_compress.model_version
    data = dict()
    model_upload_path = get_model_upload_path(compress_version, model_file_type)
    data["ai_framework_id"] = model_repo_version.ai_framework_id
    data["ai_framework_type"] = model_repo_version.ai_framework_type
    data["model_version"] = model_version
    data["model_source"] = ModelSourceTypeEnum.Compress
    data["model_net"] = model_repo_version.model_net
    data["model_file_type"] = model_file_type
    data["model_precision"] = compress_version.model_precision
    data["model_accuracy"] = compress_version.model_accuracy
    data["model_upload_path"] = model_upload_path
    data["tag_upload_path"] = model_repo_version.tag_upload_path
    data["setting_upload_path"] = model_repo_version.setting_upload_path
    data["desc"] = desc
    version_schema, _ = ModelRepoVersionSchema().load(data)
    svc = create_model_repo_svc(model_repo_version.ai_framework_type)
    svc.create_model(model_compress.model_repo_id, version_schema)
    return {}, 200


def get_model_upload_path(compress_version, model_file_type):
    """
    function：获取模型路径
    """
    model_upload_path = str()
    if model_file_type == PTModelFileTypeEnum.Origin:
        if file_storage.exists(file_storage.join(compress_version.result_path, "last.pt")):
            model_upload_path = file_storage.join(compress_version.result_path, "last.pt")
        elif file_storage.exists(file_storage.join(compress_version.result_path, "model.pt")):
            model_upload_path = file_storage.join(compress_version.result_path, "model.pt")
    elif model_file_type == PTModelFileTypeEnum.TorchScript:
        if file_storage.exists(file_storage.join(compress_version.result_path, "model.torchscript.pt")):
            model_upload_path = file_storage.join(compress_version.result_path, "model.torchscript.pt")
        else:
            raise NotFoundException(gettext("model.torchscript.pt not found"))
    return model_upload_path


def stop_compress(model_compress_id, version_id):
    """
    function:
    """
    compress_version = get_compress_version_by_id_or_ver(compress_id=model_compress_id, ver_id=version_id)
    if not compress_version:
        raise NotFoundException(gettext("model compress version does not exists, version_id: {}").format(version_id))
    # 与调度服务交换数据
    stop_schedule_task_status(version_id)
    return {}, 200


def cancel_waiting_compress(model_compress_id, version_id):
    """
    function: 取消排队
    """
    compress_version = get_compress_version_by_id_or_ver(compress_id=model_compress_id, ver_id=version_id)
    if not compress_version:
        raise NotFoundException(gettext("model compress version does not exists, version_id: {}").format(version_id))
    # 与调度服务交换数据
    cancel_schedule_task_status(version_id)
    return {}, 200


def delete_model_compress(model_compress: ModelCompressProject):
    """ """
    if not model_compress:
        raise NotFoundException(gettext("model_compress does not exists"))
    # 检查工作台状态
    if get_project_workbench(model_compress.id):
        raise ConflictException(gettext("model_compress project has workbench task"))
    # 检查是否有记录
    with sqlalchemy_session() as session:
        ver = (
            session.query(ModelCompressVersion)
            .filter(ModelCompressVersion.compress_project_id == model_compress.id)
            .filter(ModelCompressVersion.compress_source == CompressSourceTypeEnum.CompressVer)
            .first()
        )
        if ver:
            raise BadRequestException(gettext("model_compress project has compress_version"))
    # 删除所有的算法项目的工作区
    workspace = f"/workspace/compress/{model_compress.id}"
    file_storage.delete(workspace, ignore_errors=True)

    # 删除临时目录
    file_storage.delete(file_storage.join(config.TEMP_IMG_DIR, model_compress.id), ignore_errors=True)
    model_compress.delete()
