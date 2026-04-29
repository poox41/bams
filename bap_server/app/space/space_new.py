#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@CreateTime: 2022/4/20 下午3:56
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

import logging
import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from flask import g, request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import (
    require_organization_admin_with_space_id,
    require_platform_admin,
    require_space_admin,
    require_space_member,
)
from app.config.common import config
from app.filemanager.service import delete_file_manager_router
from app.k8s_client.k8s_client import (
    delete_namespace,
    update_resource_quota,
)
from app.storage.database import sqlalchemy_session
from app.user.models import User
from app.user.schema import UserSchema
from app.role.models import Role
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.utils.common import PaginationHandler
from app.scheduler.utils import delete_schedule_namespace_tasks_status

from app.space.models import Space, SpaceUserRelationship, USER_SPACE_ROLE_ADMIN
from app.space.schema import SpaceSchema
from app.space.space import (
    create_space,
    delete_dce_default_res,
    update_check_resources,
    get_space_user,
    remove_space_user,
    check_exist_project_in_space
)

executor = ThreadPoolExecutor(max_workers=5, thread_name_prefix="DCE default Delete thread-")

LOG = logging.getLogger(__name__)

DEFAULT_NAMESPACE = ["dap-system", "default", "kube-system", "dce-system"]


def get_space_admins(space):
    with sqlalchemy_session() as session:
        space_admins = (
            session.query(User)
            .join(SpaceUserRelationship, SpaceUserRelationship.user_id == User.id)
            .filter(SpaceUserRelationship.space_id == space.id, SpaceUserRelationship.role == USER_SPACE_ROLE_ADMIN)
            .all()
        )
        return space_admins


def page_list_space_view_new(organization_id):
    """
    项目组管理-租户下项目组列表
    """
    # 当前只允许平台管理员在管理员视图进行操作, 后续租户有角色后可放权给相关租户
    require_platform_admin()
    with sqlalchemy_session() as session:
        query = session.query(Space).filter(Space.deleted.is_(False), Space.organization_id == organization_id)
        name = request.args.get("name")
        if name:
            query = query.filter(Space.short_name.ilike("%{}%".format(name.replace("%", "\%"))))
        spaces = query.all()
        spaces = [space for space in spaces]
        for space in spaces:
            space.user_count = len(space.users)
            setattr(space, "admins", get_space_admins(space))
            # 从k8s中读取Resource Quota来作为标准
            # rq = get_resource_quota(name=config.RESOURCE_QUOTA_NAME, namespace=space.name)
            # space.cpu = get_whole_cpu(rq.spec.hard["limits.cpu"])
            # space.memory = get_gb_memory(rq.spec.hard["limits.memory"])
            # space.gpu = Decimal(rq.spec.hard["requests.nvidia.com/gpu"])
            session.add(space)
        return PaginationHandler(spaces)


def create_space_view(organization_id):
    """
    项目组管理-创建项目组
    :param organization_id:
    :return:
    """
    require_platform_admin()
    space_data, _ = SpaceSchema(only=("id", "name", "short_name", "cpu", "memory", "gpu", "task_count")).load(
        request.get_json()
    )
    space_name = space_data.get("name")
    short_name = space_data.get("short_name", "")
    description = space_data.get("description", None)
    cpu = space_data.get("cpu", None)
    memory = space_data.get("memory", None)
    gpu = space_data.get("gpu", None)
    task_count = space_data.get("task_count", 0)
    id = space_data.get("id", str(uuid4()))
    space = create_space(id,space_name, short_name, organization_id, description, cpu, memory, gpu, task_count)
    # 另起线程异步刪除dce默认创建的limitRange和quota
    executor.submit(delete_dce_default_res, space_name)
    return SpaceSchema().dump(space).data, 201


def get_space_view_new(organization_id, space_id):
    """
    项目组管理-获取项目组信息
    """
    require_space_member(space_id)
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.organization_id == organization_id, Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        setattr(space, "admins", get_space_admins(space))
        return SpaceSchema().dump(space).data, 200


def delete_space_view_new(organization_id, space_id):
    """
    项目组管理-删除项目组
    """
    require_platform_admin()
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        # 优先判断该项目组下是否还有业务项目未清理干净
        check_exist_project_in_space(space_id)

        if space.users:
            space_user = session.query(SpaceUserRelationship).filter(SpaceUserRelationship.space_id == space.id).all()

            for user in space_user:
                user.delete()
        #   raise ConflictException(gettext("space {} has releated users").format(space_id))
        # if space.services:
        #     return {"error_info": "space {} has releated services".format(space_id)}, 409
        # 优先通知调度服务删除该租户下任务
        delete_schedule_namespace_tasks_status(space)
        # 删除k8s的namespace
        delete_namespace(name=space.name)
        # 删除所有数据集
        from app.datasets.service import delete_space_dataset

        delete_space_dataset(space_id)

        # 删除space的dir
        from app.utils import file_storage

        space_dir = os.path.join(config.DATA_STORAGE_PATH, space.name)
        if os.path.exists(space_dir):
            file_storage.delete(space_dir)
        # 删除file_manager
        delete_file_manager_router(space_id)

        space.delete()
        session.add(space)
        return {}, 200


def update_space_view_new(organization_id, space_id):
    """
    项目组管理-更新项目组信息
    """
    require_organization_admin_with_space_id(space_id)
    space_data, _ = SpaceSchema(only=("name", "cpu", "memory", "gpu", "short_name", "task_count")).load(
        request.get_json()
    )
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        short_name = space_data.get("short_name")
        check_space = (
            session.query(Space)
            .filter(Space.short_name == short_name, Space.organization_id == organization_id, Space.id != space.id)
            .first()
        )
        if check_space:
            raise ConflictException(
                gettext("space with short_name {} already exists in organization").format(short_name)
            )
        # 检查平台资源
        update_check_resources(space_data["cpu"], space_data["gpu"], space_data["memory"], space)
        for k, v in space_data.items():
            if k in ("name", "cpu", "memory", "gpu", "task_count", "short_name"):
                setattr(space, k, v)
        # 更新resource quota
        update_resource_quota(
            name=config.RESOURCE_QUOTA_NAME, namespace=space.name, cpu=space.cpu, memory=space.memory, gpu=space.gpu
        )
        session.add(space)
        session.flush()
        return SpaceSchema().dump(space).data, 201


def list_space_user_view_new(organization_id, space_id):
    """
    项目组管理-项目组下成员列表
    """
    username = request.args.get("name")
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        if username:
            users = (
                session.query(User.id, User.username, Role.id.label("role_id"), Role.role_name)
                .outerjoin(SpaceUserRelationship, SpaceUserRelationship.user_id == User.id)
                .outerjoin(Role, Role.id == SpaceUserRelationship.space_role_id)
                .filter(
                    SpaceUserRelationship.space_id == space_id,
                    User.username.ilike("%{}%".format(username.replace("%", "\%"))),
                )
                .order_by(User.created_at.desc())
                .all()
            )
        else:
            users = (
                session.query(User.id, User.username, Role.id.label("role_id"), Role.role_name)
                .outerjoin(SpaceUserRelationship, SpaceUserRelationship.user_id == User.id)
                .outerjoin(Role, Role.id == SpaceUserRelationship.space_role_id)
                .filter(SpaceUserRelationship.space_id == space_id)
                .order_by(User.created_at.desc())
                .all()
            )
        return PaginationHandler(users)


def add_space_user_role_view_new(organization_id, space_id, user_id, sync_to_user_storage=True):
    """
    项目组管理-添加项目组成员
    """
    require_space_admin(space_id)
    space_user_data, _ = UserSchema(only=("space_role_id",)).load(request.get_json())
    with sqlalchemy_session() as session:
        space, space_role_id, space_user, user = get_space_user(session, space_id, space_user_data, user_id)
        if not space_user:
            space_user = SpaceUserRelationship(user_id=user.id, space_id=space.id, space_role_id=space_role_id)
            session.add(space_user)
        else:
            raise BadRequestException(gettext("repeat add"))
        # if sync_to_user_storage:
        #     user_storage_provider.sync_user_to_user_storage(user)
        setattr(user, "space_role_id", space_user.space_role_id)
        return UserSchema().dump(user).data, 200


def remove_space_user_view_new(organization_id, space_id, user_id):
    """
    项目组管理-移除项目组成员
    """
    require_space_admin(space_id)
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))
        remove_space_user(space, user)
    return {}, 200


def update_space_user_role_view_new(organization_id, space_id, user_id, sync_to_user_storage=True):
    """
    项目组管理-修改项目组成员角色
    """
    require_space_admin(space_id)
    space_user_data, _ = UserSchema(only=("space_role_id",)).load(request.get_json())
    with sqlalchemy_session() as session:
        space, space_role_id, space_user, user = get_space_user(session, space_id, space_user_data, user_id)
        if not space_user:
            raise BadRequestException(gettext("space {} user {} not exist").format(space.name, user.username))
        else:
            space_user.space_role_id = space_role_id
            session.add(space_user)
        # if sync_to_user_storage:
        #     user_storage_provider.sync_user_to_user_storage(user)
        setattr(user, "space_role_id", space_user.space_role_id)
        return UserSchema().dump(user).data, 200
