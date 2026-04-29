# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/25 下午1:54
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import logging, json
from decimal import Decimal
import time

from flask import g
from flask_babel import lazy_gettext as gettext
from app.scheduler.models import SCHEDULER_CALLBACK_URL
from app.scheduler.service import DapScheduleClient
from app.config.common import config
from app.space.models import Space
from app.space.space import get_remaining_resources
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import InternalServerError, NotFoundException
from app.scheduler.models import TaskModel, TaskStatusEnum, TaskTypeEnum
from app.utils.api_exception import NotFoundException, BadRequestException
from app.scheduler.models import TaskModel, TaskStatusEnum
from app.scheduler.schema import TaskDataSchema

LOG = logging.getLogger(__name__)


def create_schedule_task(task_type, data, task_name):
    cli = DapScheduleClient()
    # 提取task_id
    task_id = data.get("meta_info", {}).get("task_id")
    # 填充call_backurl
    if not data["meta_info"].get("callback_url"):
        data["meta_info"]["callback_url"] = f"{config.DAP_DAPSERVER_URL}{SCHEDULER_CALLBACK_URL}"

    res = _create_task_routing(task_type, data)
    if not (200 <= res.get("status") <= 299):
        raise InternalServerError(gettext("create schedule task failed {}").format(res["data"]))

    log_data = {
        "task_id": task_id,
        "task_name": task_name,
        "task_type": task_type,
        "task_config": data,
        "space_id": g.space.id,
        "user_id": g.user.id,
        "task_status": TaskStatusEnum.Waiting,
    }

    # 查询最新状态
    res = _check_task_status_routing(task_type, task_id)
    if res["status"] != 200:
        log_data["task_status"] = res["data"]["TaskStatus"]

    create_task_signal(log_data)
    return log_data["task_status"]


def get_schedule_task_status(task_type, task_id):
    """查询任务状态
    return: TaskStatusEnum
    """
    task = get_task(task_id)
    if not task:
        return TaskStatusEnum.Ready
    elif task.task_status in [TaskStatusEnum.Cancel, TaskStatusEnum.Success, TaskStatusEnum.Failed]:
        return task.task_status
    # elif task.updated_at + 10 > time.time():
    #     return task.task_status

    res = _check_task_status_routing(task_type, task_id)

    if res["status"] != 200:
        raise InternalServerError("schedule task status get failed")
    else:
        with sqlalchemy_session() as session:
            task.task_status = res["data"]["TaskStatus"]
            session.add(task)
        return res["data"]["TaskStatus"]


def get_schedule_task_status_v2(task_type, task_id):
    """查询任务状态, 并返回日志
    return: task_status, msg
    """
    task = get_task(task_id)
    if not task:
        return TaskStatusEnum.Ready, ""
    elif task.task_status in [TaskStatusEnum.Success]:
        return task.task_status, task.msg
    # 回调现在没有返回失败信息
    elif task.task_status == TaskStatusEnum.Failed and task.msg:
        return TaskStatusEnum.Failed, task.msg
    # 后续优化
    # elif task.updated_at + 10 > time.time():
    #     return task.task_status, task.msg

    res = _check_task_status_routing(task_type, task_id)

    if res["status"] != 200:
        raise InternalServerError("schedule task status get failed")
    else:
        with sqlalchemy_session() as session:
            task.task_status = res["data"]["TaskStatus"]
            if res["data"]["TaskStatus"] in [TaskStatusEnum.Failed, TaskStatusEnum.Pending]:
                task.msg = res["data"]["StatusInfo"]
            session.add(task)
        return res["data"]["TaskStatus"], res["data"]["StatusInfo"]


def cancel_schedule_task_status(task_id):
    """取消排队"""
    with sqlalchemy_session() as session:
        cli = DapScheduleClient()
        res = cli.cancel_task(task_id)
        if not (200 <= res.get("status") <= 299):
            LOG.warning("cancel schedule task failed {} {}".format(task_id, res["data"]))
            raise InternalServerError(gettext("stop schedule task failed plz refresh"))
        task = session.query(TaskModel).filter(TaskModel.task_id == task_id).first()
        task.task_status = TaskStatusEnum.Cancel
        session.add(task)
        session.flush()
        return task.task_status


def stop_schedule_task_status(task_id):
    """终止任务"""
    with sqlalchemy_session() as session:
        cli = DapScheduleClient()
        res = cli.stop_task(task_id)
        if not (200 <= res.get("status") <= 299):
            LOG.warning("stop schedule task failed {} {}".format(task_id, res["data"]))
            raise InternalServerError(gettext("stop schedule task failed plz refresh"))
        task = session.query(TaskModel).filter(TaskModel.task_id == task_id).first()
        task.task_status = TaskStatusEnum.Stopped
        session.add(task)
        session.flush()
        return task.task_status


def restart_schedule_task_status(task_id):
    """重启任务"""
    with sqlalchemy_session() as session:
        cli = DapScheduleClient()
        res = cli.restart_task(task_id)
        if not (200 <= res.get("status") <= 299):
            LOG.warning("restart schedule task failed {} {}".format(task_id, res["data"]))
            raise InternalServerError(gettext("restart schedule task failed plz refresh"))
        task = session.query(TaskModel).filter(TaskModel.task_id == task_id).first()
        task.task_status = TaskStatusEnum.Waiting
        session.add(task)
        session.flush()
        return task.task_status


def delete_schedule_task_status(task_id):
    """删除任务"""
    with sqlalchemy_session() as session:
        task = session.query(TaskModel).filter(TaskModel.task_id == task_id).first()
        # 找不到任务则退出
        if not task:
            return
        # 还未创建的资源删除时只需操作业务数据
        if task and task.task_status in [TaskStatusEnum.Ready, TaskStatusEnum.Cancel]:
            task.delete()
            return
        cli = DapScheduleClient()
        res = cli.delete_task(task_id)
        if not (200 <= res.get("status") <= 299):
            raise InternalServerError(gettext("delete schedule task failed {}").format(res["data"]))
        if task:
            task.delete()
        return


def delete_schedule_namespace_tasks_status(space: Space):
    """删除指定namespace下的所有任务"""
    with sqlalchemy_session() as session:
        tasks = session.query(TaskModel).filter(TaskModel.space_id == space.id)
        # 找不到任务则退出
        if not tasks:
            return
        cli = DapScheduleClient()
        res = cli.delete_tasks_of_namespace(space_name=space.name)
        if not (200 <= res.get("status") <= 299):
            raise InternalServerError(gettext("delete schedule task failed {}").format(res["data"]))
        if tasks:
            tasks.delete()
        return

def create_task_signal(data):
    """
    function: 创建task任务
    data: 任务信息数据
    """
    task_schema = TaskDataSchema().load(data)
    if task_schema.errors:
        LOG.error("task:{} created failed Because: {}".format(data.get("task_id"), task_schema.errors))
        return
    task_data = task_schema.data
    # task_data["task_config"] = task_data["task_config"]
    with sqlalchemy_session() as session:
        task = TaskModel(**task_data)
        session.add(task)
        session.flush()

    LOG.info("task:{} created".format(task_data.get("task_id")))


def update_task_status(tid, status):
    """
    function: 任务回调时更新任务统计表中的状态
    """

    with sqlalchemy_session() as session:
        task = session.query(TaskModel).filter(TaskModel.task_id == tid).first()
        if not task:
            raise NotFoundException(gettext("task:{} not exists").format(tid))
        task.task_status = status
        session.add(task)
        session.commit()


def get_all_task(space_id, task_type, task_status=None):
    """获取指定状态的任务
    不分页获取所有任务
    """
    with sqlalchemy_session() as session:
        tasks = session.query(TaskModel.task_id, TaskModel.task_status, TaskModel.task_type).filter(
            TaskModel.space_id == space_id
        )
        if task_type:
            tasks = tasks.filter(TaskModel.task_type == task_type)

        if task_status:
            if isinstance(task_status, list):
                tasks = tasks.filter(TaskModel.task_status.in_(task_status))
            else:
                tasks = tasks.filter(TaskModel.task_status == task_status)

        tasks = tasks.order_by(TaskModel.created_at.desc()).all()
        return [
            {
                "task_id": i.task_id,
                "task_status": i.task_status,
                "task_type": i.task_type,
            }
            for i in tasks
        ]


def check_resources_and_task_count(space_id, cpu, gpu, memory):
    """
    function: 创建任务时检查任务数和资源
    Parameters:
        cpu - 申请的cpu数，单位（核）
        gpu - 申请的gpu数，单位（张）
        memory - 申请的memory数，单位（Gi）
    """
    remaining_cpu, remaining_gpu, remaining_memory, remaining_task_count = get_remaining_resources(space_id)
    if remaining_task_count <= 0:
        raise BadRequestException(gettext("task_count not enough"))
    if remaining_cpu < Decimal(cpu):
        raise BadRequestException(gettext("cpu not enough"))
    if remaining_gpu < Decimal(gpu):
        raise BadRequestException(gettext("gpu not enough"))
    if remaining_memory < Decimal(memory):
        raise BadRequestException(gettext("memory not enough"))


def get_task(task_id):
    """
    function: 获取单个任务
    """
    with sqlalchemy_session() as session:
        task = session.query(TaskModel).filter(TaskModel.task_id == task_id).first()
        return task


def _check_task_status_routing(task_type, task_id):
    """检查task状态路由"""
    cli = DapScheduleClient()
    if task_type == TaskTypeEnum.Train:
        return cli.get_task(task_id, "job")
    elif task_type == TaskTypeEnum.Workbench:
        return cli.get_task(task_id, "deployment")
    elif task_type == TaskTypeEnum.PredictServer:
        return cli.get_task(task_id, "deployment")
    elif task_type == TaskTypeEnum.Compress:
        return cli.get_task(task_id, "job")
    elif task_type == TaskTypeEnum.Service:
        return cli.get_task(task_id, "deployment")
    elif task_type == TaskTypeEnum.ImgEnhancement:
        return cli.get_task(task_id, "job")
    elif task_type == TaskTypeEnum.VideoFrame:
        return cli.get_task(task_id, "job")
    elif task_type == TaskTypeEnum.Image:
        return cli.get_task(task_id, "job")
    elif task_type == TaskTypeEnum.CompressWorkbench:
        return cli.get_task(task_id, "deployment")
    else:
        raise RuntimeError("wrong task type")


def _create_task_routing(task_type, data):
    """创建task状态路由"""
    cli = DapScheduleClient()
    if task_type == TaskTypeEnum.Train:
        return cli.create_job(data)
    elif task_type == TaskTypeEnum.Workbench:
        return cli.create_deployment(data)
    elif task_type == TaskTypeEnum.PredictServer:
        return cli.create_deployment(data)
    elif task_type == TaskTypeEnum.Compress:
        return cli.create_job(data)
    elif task_type == TaskTypeEnum.Service:
        return cli.create_deployment(data)
    elif task_type == TaskTypeEnum.ImgEnhancement:
        return cli.create_job(data)
    elif task_type == TaskTypeEnum.VideoFrame:
        return cli.create_job(data)
    elif task_type == TaskTypeEnum.Image:
        return cli.create_job(data)
    elif task_type == TaskTypeEnum.CompressWorkbench:
        return cli.create_deployment(data)
    else:
        raise RuntimeError("wrong task type")
