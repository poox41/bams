# Copyright (c) 2017, DaoCloud
#
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without modification,
# are permitted provided that the following conditions are met:
#
#     * Redistributions of source code must retain the above copyright notice,
#       this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright notice,
#       this list of conditions and the following disclaimer in the documentation
#       and/or other materials provided with the distribution.
#     * Neither the name of csp nor the names of its contributors
#       may be used to endorse or promote products derived from this software
#       without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
# CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
# EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
# PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
# PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
# LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
# NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
import json
import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from uuid import uuid4

from flask import g, request
from flask_babel import lazy_gettext as gettext
from sqlalchemy import or_

import app.user.user_storage_provider_util as user_storage_provider
from app.auth.auth import (
    require_login,
    require_organization_admin,
    require_organization_admin_with_space_id,
    require_platform_admin,
    require_space_admin,
    require_space_member,
)
from app.config.common import config
from app.filemanager.service import create_file_manager, delete_file_manager_router
from app.k8s_client.k8s_client import (
    create_namespace,
    create_resource_quota,
    delete_namespace,
    get_resource_quota,
    update_resource_quota,
    delete_limit_range,
    delete_resource_quota,
    k8s_client,
)
from app.organization.models import OrganizationUserRelationship, USER_ORGANIZATION_ROLE_ADMIN
from app.organization.organization import get_organization_orm
from app.role.models import Role
from app.scheduler.models import TaskModel, TaskStatusEnum
from app.settings.settings import (
    get_settings_by_type,
    update_used_value_by_type_key,
    get_resources_assigned_count,
)
from app.algorithm_development.models import AlgorithmProject
from app.trains_dev.models import TrainDevModel
from app.model_compress.model import ModelCompressProject
from app.model_repo.models import ModelPredictServingModel
from app.space.models import Space, SpaceUserRelationship, USER_SPACE_ROLE_ADMIN
from app.space.schema import SpaceListSchema, SpaceSchema, SpaceWithUserRoleSchema, SpaceListAllUserSchema
from app.storage.database import sqlalchemy_session
from app.user.models import USER_PLATFORM_ADMIN, User
from app.user.schema import UserSchema
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.utils.common import PaginationHandler

executor = ThreadPoolExecutor(max_workers=5, thread_name_prefix="DCE default Delete thread-")

LOG = logging.getLogger(__name__)

DEFAULT_NAMESPACE = ["dap-system", "default", "kube-system", "dce-system"]


def is_default_space(space_id):
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        return True if space.name == "dap" else False


def add_space_by_organization_id_view(organization_id):
    require_organization_admin(organization_id)
    space_data, _ = SpaceSchema(only=("name", "description", "short_name")).load(request.get_json())
    with sqlalchemy_session() as session:
        space_name = space_data.get("name")
        spaces = session.query(Space).filter(Space.name == space_name).first()
        if spaces:
            raise ConflictException(gettext("space with name {} already exists").format(space_name))

        name = space_data.get("name", "")
        spaces = session.query(Space).filter(Space.name == name).first()
        if spaces:
            raise ConflictException(gettext("short_name {} already exists").format(name))
        if not len(name) or len(name) > 19 or name[0].isdigit():
            raise BadRequestException(gettext("name {} short >0 and <19  and start with digit").format(name))

        if not get_organization_orm(organization_id):
            raise NotFoundException(gettext("organization {} not exists").format(organization_id))
        space = Space(
            name=space_name,
            description=space_data.get("description", None),
            short_name=space_data.get("short_name"),
            organization_id=organization_id,
        )
        session.add(space)
        session.flush()
        return SpaceSchema().dump(space).data, 201


def get_space_admins(space):
    with sqlalchemy_session() as session:
        space_admins = (
            session.query(User)
            .join(SpaceUserRelationship, SpaceUserRelationship.user_id == User.id)
            .filter(SpaceUserRelationship.space_id == space.id, SpaceUserRelationship.role == USER_SPACE_ROLE_ADMIN)
            .all()
        )
        return space_admins


def list_space_by_organization_id_view(organization_id):
    """
    基于当前用户列出当前租户下的所有用户组
    """
    require_login()
    user_id = g.user.id

    with sqlalchemy_session() as session:
        # 平台管理员显示所有用户组
        if g.user.platform_role == USER_PLATFORM_ADMIN:
            spaces = (
                session.query(Space).filter(Space.deleted.is_(False), Space.organization_id == organization_id).all()
            )
        else:
            spaces = []
            spaces_ids = []
            # 当前用户所在的所有项目组
            space_roles = (
                session.query(SpaceUserRelationship)
                .filter(
                    SpaceUserRelationship.user_id == user_id,
                    SpaceUserRelationship.space.organization_id == organization_id,
                )
                .all()
            )

            for space_role in space_roles:
                space = space_role.space
                if space.id not in spaces_ids:
                    spaces.append(space)
        # for space in spaces:
        #     setattr(space, "admins", get_space_admins(space))
        return SpaceListSchema(many=True, only=("id", "short_name")).dump(spaces).data, 200


def delete_dce_default_res(space_name):
    # 默认的quota和limitRange没创建好，这里轮询处理，直到创建好再删除
    max_retry_times = config.QUERY_DEC_RESOURCE_MAX_RETRY_TIMES
    sleep_time = config.QUERY_DEC_RESOURCE_SLEEP_TIME
    limit_range_retry_times = 0
    while limit_range_retry_times <= max_retry_times:
        try:
            k8s_client().v1.read_namespaced_limit_range(name="dce-default-limit-range", namespace=space_name)
            break
        except Exception as e:
            time.sleep(sleep_time)
            LOG.warning("默认的limitRange未创建成功，10秒后重试! 重试状态({}/{})".format(limit_range_retry_times, max_retry_times))
            limit_range_retry_times += 1
            
    # 创建成功才执行删除操作
    if limit_range_retry_times <= max_retry_times:
        delete_limit_range("dce-default-limit-range", space_name)
    quota_retry_times = 0
    while quota_retry_times <= max_retry_times:
        try:
            k8s_client().v1.read_namespaced_resource_quota(name="best-effort", namespace=space_name)
            break
        except Exception as e:
            time.sleep(sleep_time)
            LOG.warning("默认的resourceQuota未创建成功，一秒后重试!  重试状态({}/{})".format(quota_retry_times, max_retry_times))
            quota_retry_times += 1

    # 创建成功才执行删除操作
    if quota_retry_times <= max_retry_times:
        delete_resource_quota("best-effort", space_name)


def create_space(id, space_name, short_name, organization_id, description, cpu, memory, gpu, task_count):
    with sqlalchemy_session() as session:
        if not get_organization_orm(organization_id):
            raise NotFoundException(gettext("organization {} not exists".format(organization_id)))
        spaces = session.query(Space).filter(Space.name == space_name, Space.organization_id == organization_id).first()
        if spaces:
            raise ConflictException(gettext("space with name {} already exists in organization").format(space_name))
        space = session.query(Space).filter(Space.name == space_name).first()
        if space:
            raise ConflictException(gettext("space_name {} already exists".format(space_name)))
        space = (
            session.query(Space)
            .filter(Space.short_name == short_name, Space.organization_id == organization_id)
            .first()
        )
        if space:
            raise ConflictException(
                gettext("space with short_name {} already exists in organization".format(short_name))
            )
        # 只能使用字母和数字，且不能以数字开头
        if (
            len(space_name) > 20
            or not len(space_name)
            or space_name[0].isdigit()
            or not space_name.islower()
            or "_" in space_name
        ):
            raise BadRequestException(gettext("space_name and must start with letter"))
        # short_name不能以数字开头
        if len(short_name) > 20 or not len(short_name) or short_name[0].isdigit() or "_" in short_name:
            raise BadRequestException(gettext("space_name can't start with digit"))

        # 不能在默认namespace内
        if space_name in DEFAULT_NAMESPACE:
            raise BadRequestException(gettext("space_name is not allowed"))

        if not (cpu or memory or gpu or task_count):
            raise BadRequestException("cpu, memory, task_count and gpu can't be None")
        # 检查平台资源
        add_check_resources(cpu, gpu, memory)
        # 先创建namespace
        create_namespace(space_name)
        # 创建ResourceQuota
        create_resource_quota(namespace=space_name, name=config.RESOURCE_QUOTA_NAME, cpu=cpu, memory=memory, gpu=gpu)
        # 创建space的目录
        space_dir_path = os.path.join(config.DATA_STORAGE_PATH, space_name)
        if not os.path.exists(space_dir_path):
            os.makedirs(space_dir_path)
        space = Space(
            id=id,
            name=space_name,
            description=description,
            short_name=short_name,
            organization_id=organization_id,
            cpu=cpu,
            memory=memory,
            gpu=gpu,
            task_count=task_count,
        )
        # 创建file-manager
        resources = config.FILE_MANAGER_RESOURCE.split(",")
        create_file_manager(
            space_name=space_name,
            request_cpu=resources[0],
            request_memory=resources[1],
            limit_cpu=resources[2],
            limit_memory=resources[3],
            space_id=space.id,
        )
        session.add(space)
        session.flush()
        return space


def add_check_resources(cpu, gpu, memory):
    """检查平台资源"""
    used_cpu, used_gpu, used_memory = get_resources_assigned_count()
    check_resource(cpu, gpu, memory, used_cpu, used_gpu, used_memory)


def update_check_resources(cpu, gpu, memory, space):
    """修改检查平台资源"""
    used_cpu, used_gpu, used_memory = get_resources_assigned_count()
    used_cpu -= space.cpu
    used_gpu -= space.gpu
    used_memory -= space.memory
    check_resource(cpu, gpu, memory, used_cpu, used_gpu, used_memory)


def check_resource(cpu, gpu, memory, used_cpu, used_gpu, used_memory):
    settings = get_settings_by_type("PLATFORM_RESOURCES")
    for setting in settings:
        if (
            (setting.config_key == "CPU" and Decimal(setting.config_value) - Decimal(used_cpu) < Decimal(cpu))
            or (setting.config_key == "GPU" and Decimal(setting.config_value) - Decimal(used_gpu) < Decimal(gpu))
            or (
                setting.config_key == "MEMORY"
                and Decimal(setting.config_value) - Decimal(used_memory) < Decimal(memory)
            )
        ):
            raise BadRequestException(gettext("resources has no more"))


def add_space_view():
    require_platform_admin()
    space_data, _ = SpaceSchema(
        only=("name", "short_name", "organization_id", "cpu", "memory", "gpu", "task_count")
    ).load(request.get_json())
    space_name = space_data.get("name")
    short_name = space_data.get("short_name")
    organization_id = space_data.get("organization_id")
    description = space_data.get("description", None)
    cpu = space_data.get("cpu", None)
    memory = space_data.get("memory", None)
    gpu = space_data.get("gpu", None)
    task_count = space_data.get("task_count", 0)
    space = create_space(space_name, short_name, organization_id, description, cpu, memory, gpu, task_count)
    # 另起线程异步刪除dce默认创建的limitRange和quota
    executor.submit(delete_dce_default_res, space_name)
    return SpaceSchema().dump(space).data, 201


def update_platform_resources(cpu, gpu, memory):
    settings = get_settings_by_type("PLATFORM_RESOURCES")
    for setting in settings:
        if Decimal(setting.config_value) - Decimal(setting.used_value) <= 0:
            raise BadRequestException(gettext("resources has no more"))
    for setting in settings:
        if setting.config_key == "CPU":
            update_used_value_by_type_key("PLATFORM_RESOURCES", "CPU", cpu)
        elif setting.config_key == "MEMORY":
            update_used_value_by_type_key("PLATFORM_RESOURCES", "MEMORY", memory)
        elif setting.config_key == "GPU":
            update_used_value_by_type_key("PLATFORM_RESOURCES", "GPU", gpu)


def list_space():
    with sqlalchemy_session() as session:
        spaces = session.query(Space).filter(Space.deleted.is_(False)).all()
        try:
            for space in spaces:
                rq = get_resource_quota(name=config.RESOURCE_QUOTA_NAME, namespace=space.name)
                space.cpu = get_whole_cpu(rq.spec.hard["limits.cpu"])
                space.memory = get_gb_memory(rq.spec.hard["limits.memory"])
                space.gpu = Decimal(rq.spec.hard["requests.nvidia.com/gpu"])
                session.add(space)
        except Exception as e:
            LOG.exception(e)
        return spaces


def list_space_view():
    require_platform_admin()
    with sqlalchemy_session() as session:
        query = session.query(Space).filter(Space.deleted.is_(False))
        organization_id = request.args.get("organization_id")
        if organization_id:
            query.filter(Space.organization_id == organization_id)
        spaces = query.all()
        spaces = [space for space in spaces]
        for space in spaces:
            setattr(space, "admins", get_space_admins(space))
            # 从k8s中读取Resource Quota来作为标准
            rq = get_resource_quota(name=config.RESOURCE_QUOTA_NAME, namespace=space.name)
            space.cpu = get_whole_cpu(rq.spec.hard["limits.cpu"])
            space.memory = get_gb_memory(rq.spec.hard["limits.memory"])
            space.gpu = Decimal(rq.spec.hard["requests.nvidia.com/gpu"])
            session.add(space)
        return SpaceListSchema(many=True).dump(spaces).data, 200


def delete_space_view(space_id):
    require_platform_admin()
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        if space.users:
            space_user = session.query(SpaceUserRelationship).filter(SpaceUserRelationship.space_id == space.id).all()

            for user in space_user:
                user.delete()
        #   raise ConflictException(gettext("space {} has releated users").format(space_id))
        # if space.services:
        #     return {"error_info": "space {} has releated services".format(space_id)}, 409

        # 删除k8s的namespace
        delete_namespace(name=space.name)
        # 删除所有数据集
        from app.datasets.service import delete_space_dataset

        delete_space_dataset(space_id)

        # TODO 删除所有算法工作台

        # TODO 删除所有训练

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


def get_space(space_id):
    require_space_member(space_id)
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        setattr(space, "admins", get_space_admins(space))
        # 查询k8s里面resouce quota作为cpu,memory,gpu
        # rq = get_resource_quota(name=config.RESOURCE_QUOTA_NAME, namespace=space.short_name)
        return space


def get_space_by_id(id):
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == id).first()
        return space


def get_space_view(space_id):
    require_space_member(space_id)
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        setattr(space, "admins", get_space_admins(space))
        return SpaceSchema().dump(space).data, 200


def update_space_view(space_id):

    require_organization_admin_with_space_id(space_id)
    space_data, _ = SpaceSchema(only=("name", "cpu", "memory", "gpu", "task_count")).load(request.get_json())
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        space_name = space_data.get("name")
        check_space = (
            session.query(Space)
            .filter(Space.name == space_name, Space.organization_id == space.organization_id, Space.id != space.id)
            .first()
        )
        if check_space:
            raise ConflictException(gettext("space with name {} already exists in organization").format(space_name))
        # 检查平台资源
        update_check_resources(space_data["cpu"], space_data["gpu"], space_data["memory"], space)
        for k, v in space_data.items():
            if k in ("name", "cpu", "memory", "gpu", "task_count"):
                setattr(space, k, v)
        # 更新resource quota
        update_resource_quota(
            name=config.RESOURCE_QUOTA_NAME, namespace=space.name, cpu=space.cpu, memory=space.memory, gpu=space.gpu
        )
        session.add(space)
        session.flush()
        return SpaceSchema().dump(space).data, 201


def list_space_user_view(space_id):
    require_space_admin(space_id)
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        users = [user for user in space.users]
        for user in users:
            space_user = (
                session.query(SpaceUserRelationship)
                .filter(SpaceUserRelationship.user_id == user.id)
                .filter(SpaceUserRelationship.space_id == space.id)
                .first()
            )
            setattr(user, "space_role", space_user.role)
        return UserSchema(many=True).dump(space.users).data, 200


def list_all_space_user_view():
    require_platform_admin()
    with sqlalchemy_session() as session:
        spaces = list_space()
        return SpaceListAllUserSchema(many=True).dump(spaces).data, 200


def list_space_admin(space_id):
    result = []
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        users = [user for user in space.users]
        for user in users:
            space_user = (
                session.query(SpaceUserRelationship)
                .filter(SpaceUserRelationship.user_id == user.id)
                .filter(SpaceUserRelationship.space_id == space.id)
                .first()
            )
            if space_user.role == USER_SPACE_ROLE_ADMIN:
                result.append(user)
    return users


def get_user_spaces(user):
    with sqlalchemy_session() as session:
        spaces = []
        spaces_ids = []
        space_roles = session.query(SpaceUserRelationship).filter(SpaceUserRelationship.user_id == user.id).all()
        for space_role in space_roles:
            space = space_role.space
            setattr(space, "space_role", space_role.role)
            if space.id not in spaces_ids:
                spaces.append(space)
                spaces_ids.append(space.id)

        organization_roles = (
            session.query(OrganizationUserRelationship).filter(OrganizationUserRelationship.user_id == user.id).all()
        )
        for organization_role in organization_roles:
            if organization_role.role == USER_ORGANIZATION_ROLE_ADMIN:
                for space in organization_role.organization.spaces:
                    setattr(space, "space_role", USER_ORGANIZATION_ROLE_ADMIN)
                    if space.id not in spaces_ids:
                        spaces.append(space)
                        spaces_ids.append(space.id)
        return spaces


def list_user_spaces_view():
    require_login()
    user_id = g.user.id
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))

        if g.user.platform_role == USER_PLATFORM_ADMIN:
            spaces = session.query(Space).filter().all()
            for space in spaces:
                setattr(space, "space_role", USER_PLATFORM_ADMIN)
        else:
            spaces = []
            spaces_ids = []
            space_roles = session.query(SpaceUserRelationship).filter(SpaceUserRelationship.user_id == user_id).all()
            for space_role in space_roles:
                space = space_role.space
                setattr(space, "space_role", space_role.role)
                if space.id not in spaces_ids:
                    spaces.append(space)
                    spaces_ids.append(space.id)

            organization_roles = (
                session.query(OrganizationUserRelationship)
                .filter(OrganizationUserRelationship.user_id == user_id)
                .all()
            )
            for organization_role in organization_roles:
                if organization_role.role == USER_ORGANIZATION_ROLE_ADMIN:
                    for space in organization_role.organization.spaces:
                        setattr(space, "space_role", USER_ORGANIZATION_ROLE_ADMIN)
                        if space.id not in spaces_ids:
                            spaces.append(space)
                            spaces_ids.append(space.id)

        return SpaceWithUserRoleSchema(many=True).dump(spaces).data, 200


def remove_space_user(space_base, user, sync_to_user_storage=True):
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_base.id).first()
        if user in space.users:
            # 不能移除自己
            if user.id == g.user.id:
                raise BadRequestException(gettext("can' operation"))
            space_user = (
                session.query(SpaceUserRelationship)
                .filter(SpaceUserRelationship.user_id == user.id)
                .filter(SpaceUserRelationship.space_id == space.id)
                .first()
            )
            # 平台管理员才能移除租户管理员
            if space_user.space_role_id == 1 and g.user.platform_role != USER_PLATFORM_ADMIN:
                raise BadRequestException(gettext("can' operation"))
            space.users.remove(user)
            session.add(space)
            space_user = (
                session.query(SpaceUserRelationship)
                .filter(SpaceUserRelationship.user_id == user.id)
                .filter(SpaceUserRelationship.space_id == space.id)
                .first()
            )
            if space_user:
                session.delete(space_user)
                session.add(space_user)
        session.flush()
        if sync_to_user_storage:
            user_storage_provider.sync_user_to_user_storage(user)
        session.flush()


def remove_space_user_view(space_id, user_id):
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))
        remove_space_user(space, user)
    return {}, 200


def add_or_update_space_user_view(space_id, user_id, sync_to_user_storage=True):
    require_space_admin(space_id)
    space_user_data, _ = UserSchema(only=("space_role",)).load(request.get_json())
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))
        else:
            if user.platform_role == USER_PLATFORM_ADMIN:
                raise BadRequestException(gettext("platform_admin can't add to space"))
            for space_user in space.users:
                if space_user.id == user_id:
                    raise ConflictException(gettext("The user already exists."))
        space_role = space_user_data.get("space_role")

        space_user = (
            session.query(SpaceUserRelationship)
            .filter(SpaceUserRelationship.user_id == user.id)
            .filter(SpaceUserRelationship.space_id == space.id)
            .first()
        )
        if not space_user:
            space_user = SpaceUserRelationship(user_id=user.id, space_id=space.id, role=space_role)
            session.add(space_user)
        else:
            space_user.role = space_role
            session.add(space_user)
        if sync_to_user_storage:
            user_storage_provider.sync_user_to_user_storage(user)

    setattr(user, "space_role", space_user.role)
    return UserSchema().dump(user).data, 200


def update_space_user_role_view(space_id, user_id, sync_to_user_storage=True):
    """修改菜单角色"""
    require_space_admin(space_id)
    space_user_data, _ = UserSchema(only=("space_role_id",)).load(request.get_json())
    with sqlalchemy_session() as session:
        space, space_role_id, space_user, user = get_space_user(session, space_id, space_user_data, user_id)
        if not space_user:
            raise BadRequestException(gettext("space {} user {} not exist").format(space.name, user.username))
        else:
            space_user.space_role_id = space_role_id
            session.add(space_user)
        if sync_to_user_storage:
            user_storage_provider.sync_user_to_user_storage(user)
        setattr(user, "space_role_id", space_user.space_role_id)
        return UserSchema().dump(user).data, 200


def add_space_user_role_view(space_id, user_id, sync_to_user_storage=True):
    """添加租户成员"""
    require_space_admin(space_id)
    space_user_data, _ = UserSchema(only=("space_role_id",)).load(request.get_json())
    with sqlalchemy_session() as session:
        space, space_role_id, space_user, user = get_space_user(session, space_id, space_user_data, user_id)
        if not space_user:
            space_user = SpaceUserRelationship(user_id=user.id, space_id=space.id, space_role_id=space_role_id)
            session.add(space_user)
        else:
            raise BadRequestException(gettext("repeat add"))
        if sync_to_user_storage:
            user_storage_provider.sync_user_to_user_storage(user)
        setattr(user, "space_role_id", space_user.space_role_id)
        return UserSchema().dump(user).data, 200


def get_space_user(session, space_id, space_user_data, user_id):
    space = session.query(Space).filter(Space.id == space_id).first()
    if not space:
        raise NotFoundException(gettext("space {} does not exists").format(space_id))
    user = session.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException(gettext("user {} does not exists").format(user_id))
    space_role_id = space_user_data.get("space_role_id")
    space_user = (
        session.query(SpaceUserRelationship)
        .filter(SpaceUserRelationship.user_id == user.id, SpaceUserRelationship.space_id == space.id)
        .first()
    )
    return space, space_role_id, space_user, user


def list_space_users_view(space_id):
    """成员列表"""
    username = request.args.get("username")
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {} does not exists").format(space_id))
        if username:
            users = (
                session.query(User.id, User.username, Role.id, Role.role_name)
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


def page_list_space_view():
    """分页查询租户列表"""
    require_platform_admin()
    with sqlalchemy_session() as session:
        query = session.query(Space).filter(Space.deleted.is_(False))
        organization_id = request.args.get("organization_id")
        if organization_id:
            query = query.filter(Space.organization_id == organization_id)
        name = request.args.get("name")
        if name:
            query = query.filter(Space.name.ilike("%{}%".format(name.replace("%", "\%"))))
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
            query = query.filter(Space.name.ilike("%{}%".format(name.replace("%", "\%"))))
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


def remaining_resources(space_id):
    """剩余资源量"""

    remaining_cpu, remaining_gpu, remaining_memory, remaining_task_count = get_remaining_resources(space_id)
    return {
        "cpu": str(remaining_cpu),
        "gpu": str(remaining_gpu),
        "memory": str(remaining_memory),
        "task_count": remaining_task_count,
    }


def get_remaining_resources(space_id):
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise BadRequestException(gettext("space does not exists"))
        used_cpu, used_gpu, used_memory, running_task_count = get_resources_used_count(space_id)
        remaining_cpu = (space.cpu - used_cpu).quantize(Decimal("0.00"))
        remaining_gpu = (space.gpu - used_gpu).quantize(Decimal("0"))
        remaining_memory = (space.memory - used_memory).quantize(Decimal("0.00"))
        remaining_task_count = space.task_count - running_task_count
        remaining_cpu = remaining_cpu if remaining_cpu > 0 else 0
        remaining_gpu = remaining_gpu if remaining_gpu > 0 else 0
        remaining_memory = remaining_memory if remaining_memory > 0 else 0
        remaining_task_count = remaining_task_count if remaining_task_count > 0 else 0
        return remaining_cpu, remaining_gpu, remaining_memory, remaining_task_count


def get_gb_memory(memory):
    """
    得到单位为Gi的内存数
    """
    if memory.find("Mi") != -1:
        return Decimal(memory[:-2]) / Decimal(1024)
    elif memory.find("Gi") != -1:
        return Decimal(memory[:-2])
    else:
        return Decimal(memory)


def get_whole_cpu(cpu):
    """
    得到单位为核的cpu数
    """
    if cpu.find("m") != -1:
        return Decimal(cpu[:-1]) / Decimal(1000)
    else:
        return Decimal(cpu)


def get_resources_used_count(space_id):
    """系统资源使用数"""
    used_cpu = Decimal("0.00")
    used_gpu = Decimal("0")
    used_memory = Decimal("0.00")
    with sqlalchemy_session() as session:
        running_tasks = (
            session.query(TaskModel)
            .filter(TaskModel.space_id == space_id)
            .filter(
                TaskModel.task_status.in_(
                    [
                        TaskStatusEnum.Waiting,
                        TaskStatusEnum.Pending,
                        TaskStatusEnum.Running,
                        TaskStatusEnum.Creating,
                    ]
                )
            )
            .all()
        )
        for task in running_tasks:
            task_config = task.task_config
            if not isinstance(task_config, dict):
                task_json = json.loads(task_config)
            else:
                task_json = task_config
            if (
                "containers" in task_json
                and len(task_json["containers"]) > 0
                and "resource" in task_json["containers"][0]
                and "limit" in task_json["containers"][0]["resource"]
            ):
                limit = task_json["containers"][0]["resource"]["limit"]
                used_cpu += Decimal(limit["cpu"])
                used_gpu += Decimal(limit["gpu"])
                used_memory += Decimal(limit["memory"])
    return (
        (used_cpu / 1000).quantize(Decimal("0.00")),
        used_gpu,
        (used_memory / 1024).quantize(Decimal("0.00")),
        len(running_tasks),
    )


def check_exist_project_in_space(space_id):
    '''
    function: 检查当前项目组是否还存在可用的业务项目
    :param space: Space class instance
    '''
    with sqlalchemy_session() as session:
        # 数据集检查: pass

        # 算法项目检查
        algorithms = session.query(AlgorithmProject).filter(
            AlgorithmProject.space_id == space_id
        ).first()
        if algorithms:
            raise ConflictException(gettext("has an algorithm project:{} exists in the space".format(algorithms.name)))
        # 训练任务检查: pass

        # 模型压缩项目检查
        compress = session.query(ModelCompressProject).filter(
            ModelCompressProject.space_id == space_id
        ).first()
        if compress:
            raise ConflictException(gettext("has an compress project:{} exists in the space".format(compress.name)))
        # 模型仓库项目检查: pass

        # 模型服务项目检查
        model_service = session.query(ModelPredictServingModel).filter(
            ModelPredictServingModel.space_id == space_id
        ).first()
        if model_service:
            raise ConflictException(gettext("has an model_service project:{} exists in the space".format(model_service.name)))
    return False