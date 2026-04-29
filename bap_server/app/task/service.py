#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/8 17:29
"""
import logging
import json
from decimal import Decimal

from flask_babel import lazy_gettext as gettext

from app.algorithm_development.workbench import stop_workbench_task, cancel_workbench_task
from app.enhancement.service import cancel_enhancement_task_job, stop_enhancement_task_job
from app.model_images.service import get_model_images_detail
from app.model_repo.predict import get_predict_server_by_id
from app.model_service.service import get_model_service_detail
from app.scheduler.models import TaskModel, TaskTypeEnum, TaskStatusEnum
from app.scheduler.utils import cancel_schedule_task_status, stop_schedule_task_status
from app.space.models import Space
from app.space.space import get_resources_used_count
from app.storage.database import sqlalchemy_session
from app.trains_dev.service import cancel_waiting_train, stop_train
from app.user.models import User
from app.utils.api_exception import NotFoundException, BadRequestException
from app.utils.common import PaginationHandler
from app.algorithm_development.models import WorkBench
from app.algorithm_development.service import get_algorithm_development
from app.model_compress.service import get_compress
from app.model_compress.model import ModelCompressProject
from app.model_repo.models import ModelPredictServingModel
from app.enhancement.models import EnhancementTaskModel
from app.dataspace.models import DataWorkSpaceModel

LOG = logging.getLogger(__name__)


class OperateTaskSuper(object):
    """任务操作抽象类"""

    def operate(self, task_id, space_id, status):
        pass


class OperateWorkBenchTask(OperateTaskSuper):
    """算法工作台任务操作"""

    def operate(self, task_id, space_id, status):
        if status == TaskStatusEnum.Cancel:
            cancel_workbench_task(task_id)
        elif status == TaskStatusEnum.Stopped:
            stop_workbench_task(task_id)
        else:
            raise BadRequestException(gettext("status {} not found").format(status))


class OperateTrainTask(OperateTaskSuper):
    """模型训练任务操作"""

    def operate(self, task_id, space_id, status):
        if status == TaskStatusEnum.Cancel:
            cancel_waiting_train(space_id=space_id, train_id=task_id)
        elif status == TaskStatusEnum.Stopped:
            stop_train(space_id=space_id, train_id=task_id)
        else:
            raise BadRequestException(gettext("status {} not found").format(status))


class OperateCompressTask(OperateTaskSuper):
    """压缩任务操作"""

    def operate(self, task_id, space_id, status):
        if status == TaskStatusEnum.Cancel:
            cancel_schedule_task_status(task_id)
        elif status == TaskStatusEnum.Stopped:
            stop_schedule_task_status(task_id)
        else:
            raise BadRequestException(gettext("status {} not found").format(status))


class OperateEnhancementTask(OperateTaskSuper):
    """
    图像增强操作
    """

    def operate(self, task_id, space_id, status):
        if status == TaskStatusEnum.Cancel:
            cancel_enhancement_task_job(space_id, task_id)
        # 终止任务
        elif status == TaskStatusEnum.Stopped:
            stop_enhancement_task_job(space_id, task_id)


class OperateModelService(OperateTaskSuper):
    """
    模型服务操作
    """

    def operate(self, task_id, space_id, status):
        if status == TaskStatusEnum.Cancel:
            model_service = get_model_service_detail(space_id, task_id)
            cancel_schedule_task_status(model_service.id)
        # 终止任务
        elif status == TaskStatusEnum.Stopped:
            model_service = get_model_service_detail(space_id, task_id)
            stop_schedule_task_status(model_service.id)


class OperateModelPredict(OperateTaskSuper):
    """
    模型推理
    """

    def operate(self, task_id, space_id, status):
        if status == TaskStatusEnum.Cancel:
            predict_server = get_predict_server_by_id(space_id, task_id)
            cancel_schedule_task_status(predict_server.id)
            # 终止任务
        elif status == TaskStatusEnum.Stopped:
            predict_server = get_predict_server_by_id(space_id, task_id)
            stop_schedule_task_status(predict_server.id)


class OperateModelImage(OperateTaskSuper):
    """
    模型镜像
    """

    def operate(self, task_id, space_id, status):
        if status == TaskStatusEnum.Cancel:
            model_image = get_model_images_detail(space_id, task_id)
            cancel_schedule_task_status(task_id)
        elif status == TaskStatusEnum.Stopped:
            model_image = get_model_images_detail(space_id, task_id)
            stop_schedule_task_status(model_image.id)


strategy = dict()
strategy.setdefault(TaskTypeEnum.Workbench, OperateWorkBenchTask())
strategy.setdefault(TaskTypeEnum.CompressWorkbench, OperateWorkBenchTask())
strategy.setdefault(TaskTypeEnum.Service, OperateModelService())
strategy.setdefault(TaskTypeEnum.Train, OperateTrainTask())
strategy.setdefault(TaskTypeEnum.ImgEnhancement, OperateEnhancementTask())
strategy.setdefault(TaskTypeEnum.PredictServer, OperateModelPredict())
strategy.setdefault(TaskTypeEnum.Compress, OperateCompressTask())
strategy.setdefault(TaskTypeEnum.Image, OperateModelImage())


class OperateContext:
    """
    操作工厂
    """

    @staticmethod
    def get_operator(task_type) -> OperateTrainTask:
        return strategy.get(task_type)


def list_task(space_id, task_type, username, begin_time, end_time, task_status, paginated=True):
    """
    function:列出任务
    """
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        query = session.query(TaskModel).filter(TaskModel.space_id == space_id)
        if task_type:
            query = query.filter(TaskModel.task_type == task_type)
        if username:
            users = session.query(User).filter(User.username.ilike("%{}%".format(username.replace("%", "\%")))).all()
            user_ids = list()
            for user in users:
                user_ids.append(user.id)
            query = query.filter(TaskModel.user_id.in_(user_ids))
        if begin_time:
            query = query.filter(TaskModel.created_at >= begin_time)
        if end_time:
            query = query.filter(TaskModel.created_at <= end_time)
        if task_status:
            query = query.filter(TaskModel.task_status == task_status)
        query = query.order_by(TaskModel.created_at.desc()).all()
        for q in query:
            resources = {}
            if q.task_config:
                task_config = q.task_config
                # 兼容部分配置文件是json格式的str类型
                if isinstance(q.task_config, str):
                    task_config = json.loads(q.task_config)
                # 现在是单容器, 多容器时资源需要累加
                resources = task_config.get("containers", [{}])[0].get("resource", {}).get("request")
            setattr(q, "resources_info", resources)
            if q.task_status in [TaskStatusEnum.Pending, TaskStatusEnum.Failed]:
                setattr(q, "task_msg", q.msg)
        if paginated:
            return PaginationHandler(query)
        else:
            return query


def operate_task(space_id, task_id, task_type, task_status):
    """
    function: 操作任务
    """
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        task = (
            session.query(TaskModel).filter(TaskModel.task_id == task_id).filter(TaskModel.space_id == space_id).first()
        )
        if not task:
            raise NotFoundException(gettext("task {} does not exist").format(task_id))
        op = OperateContext().get_operator(task_type)
        if not op:
            raise NotFoundException(gettext("task_type {} not found").format(task_type))
        op.operate(task_id=task_id, space_id=space_id, status=task_status)


def get_resource_task(space_id):
    """
    function: 获取租户资源和任务的情况
    """
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        used_cpu, used_gpu, used_memory, running_task_count = get_resources_used_count(space_id)
        all_task = session.query(TaskModel).filter(TaskModel.space_id == space_id).all()
        success_count = len(list(filter(lambda task: task.task_status == TaskStatusEnum.Success, all_task)))
        failed_count = len(list(filter(lambda task: task.task_status == TaskStatusEnum.Failed, all_task)))
        waiting_count = len(list(filter(lambda task: task.task_status == TaskStatusEnum.Waiting, all_task)))
        creating_count = len(list(filter(lambda task: task.task_status == TaskStatusEnum.Creating, all_task)))
        running_count = len(list(filter(lambda task: task.task_status == TaskStatusEnum.Running, all_task)))
        return {
            "cpu": str(space.cpu.quantize(Decimal("0.00"))),
            "used_cpu": str(used_cpu),
            "gpu": str(space.gpu.quantize(Decimal("0.00"))),
            "used_gpu": str(used_gpu),
            "memory": str(space.memory.quantize(Decimal("0.00"))),
            "used_memory": str(used_memory),
            "task_running_count": running_count,
            "task_count": len(all_task),
            "task_success_count": success_count,
            "task_failed_count": failed_count,
            "task_waiting_count": waiting_count,
            "task_creating_count": creating_count,
        }


def get_jump_info(space_id, task_type, task_id):
    """
    function: 获取资源任务跳转信息
    """
    with sqlalchemy_session() as session:
        jump_data = {}
        # 算法工作台
        if task_type == TaskTypeEnum.Workbench:
            workbench = session.query(WorkBench).filter(WorkBench.id == task_id).first()
            if workbench:
                algorithm_project = get_algorithm_development(workbench.project_id)
                jump_data['project_id'] = algorithm_project.id if algorithm_project else ""
                jump_data['project_type'] = algorithm_project.project_type if algorithm_project else ""
            else:
                raise NotFoundException(gettext('not found workbench'))
        elif task_type == TaskTypeEnum.CompressWorkbench:
            workbench = session.query(WorkBench).filter(WorkBench.id == task_id).first()
            if workbench:
                model_compress = session.query(ModelCompressProject).filter(
                    ModelCompressProject.id == workbench.project_id
                ).first()
                jump_data['project_id'] = model_compress.id if model_compress else ""
                jump_data['project_name'] = model_compress.name if model_compress else ""
            else:
                raise NotFoundException(gettext('not found workbench'))
        # 压缩任务
        elif task_type == TaskTypeEnum.Compress:
            compress = get_compress(task_id)
            jump_data['compress_version_id'] = task_id
            jump_data['compress_project_id'] = compress.compress_project_id if compress else ""
            jump_data['compress_type'] = compress.compress_project.compress_type if compress and compress.compress_project else ""
        # 模型推理
        elif task_type == TaskTypeEnum.PredictServer:
            model_predict = session.query(ModelPredictServingModel).filter(ModelPredictServingModel.id == task_id).first()
            jump_data['model_predict_id'] = task_id
            jump_data['model_version_id'] = model_predict.model_version_id if model_predict else ""
            jump_data['model_repo_id'] = model_predict.model_repo.model_repo_id if model_predict and model_predict.model_repo else ""
        # 批量图像增强
        elif task_type == TaskTypeEnum.ImgEnhancement:
            enhancement = session.query(EnhancementTaskModel).filter(EnhancementTaskModel.id == task_id).first()
            jump_data['workspace_id'] = enhancement.data_workspace_id if enhancement else ""
            dataspace = session.query(DataWorkSpaceModel).filter(DataWorkSpaceModel.id == enhancement.data_workspace_id).first()
            jump_data['workspace_name'] = dataspace.name if dataspace else ""
        else:
            raise NotFoundException(gettext("No related tasks found"))

        return jump_data, 200


