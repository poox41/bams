# -*- coding: utf-8 -*-

import logging

import pystache
from flask import request, g
from flask_babel import gettext

from app.ai_frameworks.service import get_framework_by_id
from app.algorithm_development.models import WorkBench, AlgorithmProject
from app.scheduler.models import TaskStatusEnum
from app.scheduler.models import TaskTypeEnum
from app.config.common import config
from app.scheduler.utils import (
    cancel_schedule_task_status,
    create_schedule_task,
    delete_schedule_task_status,
    get_schedule_task_status_v2,
    restart_schedule_task_status,
    stop_schedule_task_status,
)
from app.storage.database import sqlalchemy_session
from app.template.service import get_template_by_id
from app.utils import file_storage
from app.algorithm_development.models import WorkbenchTypeEnum

BASE_PATH = config.DATA_STORAGE_PATH
ALGORITHM_WORKBENCH_YAML = config.ALGORITHM_WORKBENCH_YAML
LOG = logging.getLogger(__name__)


def create_workbench_deployment(workbench: WorkBench, name):
    """创建工作台"""
    with sqlalchemy_session() as session:
        tmpl = {
            "enable_service": True,
            "replicas": 1,
            "name": "workbench-" + workbench.id,
            "meta_info": {"callback_url": "", "namespace": g.space.name, "task_id": workbench.id},
            "service_info": {"port": [8888], "target_port": [8888], "service_name": f"notebook-{workbench.id}"},
        }
        framework = get_framework_by_id(workbench.framework_id)

        container = {}
        container["commands"] = ["/run_jupyter.sh"]
        container["ports"] = [8888]
        container["work_dir"] = "/workspace"
        container["name"] = "notebook"

        # 组装args
        container["args"] = []
        for i in range(len(framework.parameter["args"])):
            container["args"].append(
                pystache.render(
                    framework.parameter["args"][i],
                    {
                        "TOKEN": workbench.id,
                        "BASE_URL": f"notebook_{g.space.name}_{workbench.id}",
                        "NOTEBOOK_DIR": config.NOTEBOOK_DIR,
                    },
                )
            )

        # 组装资源配置
        container["resource"] = {
            "limit": {
                "cpu": int(workbench.container_resource_json["cpu"] * 1000),
                "memory": int(workbench.container_resource_json["memory"] * 1024),
                "gpu": workbench.container_resource_json.get("gpu", 0),
            },
            "request": {
                "cpu": int(workbench.container_resource_json["cpu"] * 1000),
                "memory": int(workbench.container_resource_json["memory"] * 1024),
                "gpu": workbench.container_resource_json.get("gpu", 0),
            },
        }

        # 组装envs
        container["envs"] = []

        # 组装容器mounts
        container["mounts"] = []
        container["mounts"].append({"name": "code", "mount_path": workbench.container_code_path})
        container["mounts"].append({"name": "dataset", "mount_path": workbench.container_dataset_path})
        container["mounts"].append({"name": "result", "mount_path": workbench.container_result_path})
        container["mounts"].append({"name": "pretrain", "mount_path": "/workspace/pretrain-models"})

        # 处理镜像
        if workbench.container_resource_json["gpu"] != 0:
            container["image"] = framework.parameter["gpu_image"]
        else:
            container["image"] = framework.parameter["cpu_image"]

        tmpl["containers"] = [container]
        tmpl["enable_service"] = True

        tmpl["volumes"] = []
        tmpl["volumes"].append({"name": "code", "host_path": file_storage.path_hijack(workbench.code_path)})
        tmpl["volumes"].append({"name": "dataset", "host_path": file_storage.path_hijack(workbench.dataset_path)})
        tmpl["volumes"].append({"name": "result", "host_path": file_storage.path_hijack(workbench.result_path)})
        tmpl["volumes"].append({"name": "pretrain", "host_path": file_storage.path_hijack(config.PRETRAIN_MODEL_PATH)})
        if workbench.workbench_type == WorkbenchTypeEnum.ModelRepo:
            res = create_schedule_task(TaskTypeEnum.CompressWorkbench, tmpl, name)
        else:
            res = create_schedule_task(TaskTypeEnum.Workbench, tmpl, name)
        setattr(workbench, "workbench_status", res)
        session.add(workbench)
        session.flush()
        return workbench


def create_precode_dir(workbench_code_path, template_id):
    """通过模版id初始化工作台代码"""
    tm = get_template_by_id(template_id)
    file_storage.copy_dir(tm.path, workbench_code_path)


def delete_algorithm_development_workbench(workbench: WorkBench):
    """关闭算法工作台"""
    with sqlalchemy_session() as session:
        # 调取接口删除k8s中的资源
        try:
            delete_schedule_task_status(workbench.id)
        except Exception as e:
            LOG.warning(f"delete {workbench.id} {str(e)}")
        workbench.delete()

    return {}, 200


def get_project_workbench(project_id="", workbench_id=""):
    """通过project_id或者workbench_id获取工作台
    project_id: 关联工作台的业务id
    workbench_id: 工作台id
    """
    with sqlalchemy_session() as session:
        algorithm_workbench = session.query(WorkBench)
        if project_id:
            algorithm_workbench = algorithm_workbench.filter(WorkBench.project_id == project_id)
        if workbench_id:
            algorithm_workbench = algorithm_workbench.filter(WorkBench.id == workbench_id)
        wb = algorithm_workbench.order_by(WorkBench.created_at.desc()).first()
        if wb:
            status, msg = get_schedule_task_status_v2(TaskTypeEnum.Workbench, wb.id)
            setattr(wb, "workbench_status", status)
            setattr(wb, "workbench_msg", msg)
            if wb.workbench_status == TaskStatusEnum.Running:
                wb.jupyter_url = f"/notebook_{g.space.name}_{wb.id}/lab?token={wb.id}"
        return wb


def cancel_workbench_task(workbench_id):
    """工作台取消排队"""
    status = cancel_schedule_task_status(workbench_id)
    return status


def stop_workbench_task(workbench_id):
    """工作台终止"""
    status = stop_schedule_task_status(workbench_id)
    return status


def restart_workbench_task(workbench_id):
    """工作台重启"""
    status = restart_schedule_task_status(workbench_id)
    return status


def delete_workbench_task(workbench_id):
    """关闭算法工作台"""
    workbench = get_project_workbench(workbench_id=workbench_id)
    if not workbench:
        return
    delete_schedule_task_status(workbench.id)
    workbench.delete()
    return
