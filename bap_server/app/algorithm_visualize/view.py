# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

from flask import g, request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import get_current_user, require_login
from app.scheduler.utils import get_schedule_task_status_v2
from app.scheduler.models import TaskTypeEnum
from app.utils.api_exception import ForbiddenException, NotFoundException

from app.algorithm_visualize.schema import ComponentSchema, CanvasSchema
from app.algorithm_visualize.models import CanvasStatusEnum
from app.algorithm_visualize.service import (
    get_component_log_by_id,
    get_all_component_status,
    get_train_by_canvas,
    get_canvas_by_id,
)
from app.algorithm_visualize.service import (
    list_components,
    create_component,
    get_component,
    update_component,
    save_canvas,
    get_canvas,
    delete_canvas_training,
    cancel_canvas_training,
    stop_canvas_training,
)


def list_components_view(space_id, algorithm_id):
    """
    组件列表
    """
    require_login()
    name = request.args.get("name")
    first_cat = request.args.get("first_cat")
    second_cat = request.args.get("second_cat")

    # 支持多个分类
    # first_cat_ids = first_cat.split(",")
    # second_cat_ids = first_cat.split(",")
    return list_components(space_id, algorithm_id, name=name, first_cat=first_cat, second_cat=second_cat)


def create_components_view():
    """
    创建组件
    """
    require_login()

    component_data, _ = ComponentSchema().load(request.get_json())

    return create_component(component_data)


def get_component_view(component_id):
    """
    组件详情
    """
    require_login()

    component = get_component(component_id)
    if not component:
        raise NotFoundException(gettext("component with id {} does not exists".format(component_id)))
    return ComponentSchema().dump(component).data, 200


def update_component_view(component_id):
    """
    更新组件信息
    """
    require_login()

    component_data, _ = ComponentSchema(exclude=("id")).load(request.get_json())

    return update_component(component_id, component_data)


def save_canvas_view(space_id, algorithm_id):
    """
    保存画布
    """
    require_login()

    current_user = get_current_user()
    user_id = current_user.id
    user_name = current_user.name
    canvas_data, _ = CanvasSchema().load(request.get_json())
    canvas_data["user_id"] = user_id
    canvas_data["username"] = user_name
    to_train = True if canvas_data.get("to_train") else False
    return save_canvas(space_id, algorithm_id, canvas_data, to_train=to_train)


def get_canvas_view(space_id, algorithm_id):
    """
    画布详情
    """
    require_login()

    canvas = get_canvas(space_id, algorithm_id)
    if not canvas:
        return {}, 200
    return CanvasSchema().dump(canvas).data, 200


def delete_canvas_view(space_id, algorithm_id, canvas_id):
    """
    退出训练模式
    """
    require_login()

    canvas = get_canvas(space_id, algorithm_id)
    if not canvas:
        raise NotFoundException(gettext("canvas with algorithm_id {} does not exists".format(algorithm_id)))

    return delete_canvas_training(algorithm_id, canvas_id)


def cancel_canvas_view(space_id, algorithm_id, canvas_id):
    """
    取消当前画布的训练排队状态
    """
    require_login()

    canvas = get_canvas(space_id, algorithm_id)
    if not canvas:
        raise NotFoundException(gettext("canvas with algorithm_id {} does not exists".format(algorithm_id)))

    return cancel_canvas_training(algorithm_id, canvas_id)


def stop_canvas_view(space_id, algorithm_id, canvas_id):
    """
    终止当前画布的训练
    """
    require_login()

    canvas = get_canvas(space_id, algorithm_id)
    if not canvas:
        raise NotFoundException(gettext("canvas with algorithm_id {} does not exists".format(algorithm_id)))

    return stop_canvas_training(algorithm_id, canvas_id)


def get_single_component_log(space_id, algorithm_id, canvas_id, component_id):
    # 画布未训练禁止查询日志
    canvas = get_canvas_by_id(canvas_id)
    if canvas.status != CanvasStatusEnum.Archived:
        return ForbiddenException(gettext("the canvas with status {} can't query log".format(canvas_id)))
    train = get_train_by_canvas(algorithm_id, canvas_id)

    log_path = f"workspace/train/{train.id}/log"

    log = get_component_log_by_id(log_path, component_id)
    return log, 200


def get_component_logs(space_id, algorithm_id, canvas_id):
    # 画布未训练禁止查询日志
    canvas = get_canvas_by_id(canvas_id)
    if canvas.status != CanvasStatusEnum.Archived:
        return ForbiddenException(gettext("the canvas with status {} can't query log".format(canvas_id)))

    train = get_train_by_canvas(algorithm_id, canvas_id)

    train_status, msg = get_schedule_task_status_v2(TaskTypeEnum.Train, train.id)
    log_path = f"workspace/train/{train.id}/log"

    logs = get_all_component_status(log_path, train_status)

    data = {
        "run_status": train_status,
        "logs": logs,
    }
    return data, 200
