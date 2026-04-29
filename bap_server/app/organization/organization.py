#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@CreateTime: 2022/4/19 下午3:56
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

import logging

from flask import g, request
from flask_babel import lazy_gettext as gettext

import app.user.user_storage_provider_util as user_storage_provider
from app.auth.auth import require_login, require_organization_admin, require_organization_member, require_platform_admin
from app.space.models import Space, SpaceUserRelationship
from app.space.schema import SpaceListSchema
from app.storage.database import sqlalchemy_session
from app.user.models import User, USER_PLATFORM_ADMIN
from app.user.schema import UserSchema
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.utils.common import PaginationHandler
from .models import (
    Organization,
    OrganizationUserRelationship,
    USER_ORGANIZATION_ROLE_ADMIN,
    USER_ORGANIZATION_ROLE_MEMBER,
)
from .schema import OrganizationSchema, OrganizationSpaceSchema, OrganizationUserSchema

LOG = logging.getLogger(__name__)


def list_user_organizations_view():
    """
    租户管理-获取当前用户所属所有租户和项目组
    """
    require_login()
    user = g.user
    with sqlalchemy_session() as session:
        # 平台管理员展示所有租户
        if g.user.platform_role == USER_PLATFORM_ADMIN:
            organizations = session.query(Organization).filter(Organization.deleted == False).all()
            organization_shcema = (
                OrganizationSpaceSchema(many=True, only=("id", "short_name", "spaces")).dump(organizations).data
            )

            for organization in organization_shcema:
                #     setattr(organization, "organization_role", USER_PLATFORM_ADMIN)
                spaces = (
                    session.query(Space)
                    .filter(Space.deleted.is_(False), Space.organization_id == organization["id"])
                    .all()
                )
                spaces_schema = SpaceListSchema(many=True, only=("id", "short_name")).dump(spaces).data
                organization["spaces"] = spaces_schema
        else:
            organizations = []
            organizations_roles = (
                session.query(OrganizationUserRelationship)
                .filter(OrganizationUserRelationship.user_id == user.id)
                .all()
            )
            for organizations_role in organizations_roles:
                organization = organizations_role.organization
                # setattr(organization, "organization_role", organizations_role.role)
                organizations.append(organization)

            organization_shcema = (
                OrganizationSpaceSchema(many=True, only=("id", "short_name", "spaces")).dump(organizations).data
            )
            for organization in organization_shcema:
                # 当前用户所在的所有项目组
                spaces = []
                spaces_ids = []
                space_roles = (
                    session.query(SpaceUserRelationship)
                    .filter(
                        SpaceUserRelationship.user_id == user.id,
                    )
                    .all()
                )

                for space_role in space_roles:
                    space = space_role.space
                    if space.organization_id == organization["id"] and (space.id not in spaces_ids):
                        spaces.append(space)
                spaces_schema = SpaceListSchema(many=True, only=("id", "short_name")).dump(spaces).data
                organization["spaces"] = spaces_schema
        return organization_shcema


def list_organizations_view():
    """
    租户管理-租户列表
    """
    require_platform_admin()
    with sqlalchemy_session() as session:
        organizations = session.query(Organization).filter(Organization.deleted == False).filter()
        name = request.args.get("name")
        if name:
            organizations = organizations.filter(Organization.short_name.ilike("%{}%".format(name.replace("%", "\%"))))
        organizations = organizations.all()
        if organizations:
            for organization in organizations:
                spaces = session.query(Space).filter(Space.organization_id == organization.id).all()
                setattr(organization, "space_counts", len(spaces))
        return PaginationHandler(organizations)


def check_organization_exists(short_name, name=None, exclude_organization_id=None):
    with sqlalchemy_session() as session:
        query = session.query(Organization).filter(Organization.deleted == False)
        if exclude_organization_id:
            query = query.filter(Organization.id != exclude_organization_id)
        if short_name and query.filter(Organization.short_name == short_name).first():
            raise ConflictException(gettext("organization with short_name {} already exists").format(short_name))
        if name and query.filter(Organization.name == name).first():
            raise ConflictException(gettext("organization with name {} already exists").format(name))
        # 只能使用字母和数字，且不能以数字开头
        if (
            len(name) > 20
            or not len(name)
            or name[0].isdigit()
            or "_" in name
        ):
            raise BadRequestException(gettext("organization_name and must start with letter"))
        if len(name) < 4:
            raise ConflictException(gettext("The minimum length of name should be greater than 4"))
        if len(short_name) < 4:
            raise ConflictException(gettext("The minimum length of short_name should be greater than 4"))
    return True


def create_organizations(name, description, short_name, id, auto_create_space=False):
    # from app.space.space import create_space
    with sqlalchemy_session() as session:
        check_organization_exists(short_name, name)
        organization = Organization(
            name=name,
            description=description,
            short_name=short_name,
        )
        if id:
            organization.id = id
        session.add(organization)
        session.flush()
        # if auto_create_space:
        #     create_space(name, short_name, organization.id, description)
    return organization


def create_organizations_view():
    """
    租户管理-创建租户
    """
    require_platform_admin()
    organization_data, _ = OrganizationSchema(only=("name", "description", "short_name", "id")).load(request.get_json())
    organization = create_organizations(
        organization_data.get("name"), organization_data.get("description"),
        organization_data.get("short_name"), organization_data.get("id")
    )
    return OrganizationSchema().dump(organization).data, 201


def get_organization_orm(organization_id):
    with sqlalchemy_session() as session:
        organization = session.query(Organization).filter(Organization.id == organization_id).first()
        return organization


def get_organization_view(organization_id):
    """
    租户管理-租户详情
    """
    require_platform_admin()
    organization = get_organization_orm(organization_id)
    if not organization:
        raise NotFoundException(gettext("organization with id {} does not exists").format(organization_id))
    result = OrganizationSchema().dump(organization).data
    return result, 200


def update_organization_view(organization_id):
    """
    租户管理-更新租户信息  当前只支持更新租户描述信息
    """
    require_platform_admin()
    organization_data, _ = OrganizationSchema().load(request.get_json())
    with sqlalchemy_session() as session:
        organization = get_organization_orm(organization_id)
        if not organization:
            raise NotFoundException(gettext("organization with id {} does not exists").format(organization_id))
        # if organization_data.get("name"):
        #     organization.name = organization_data.get("name")

        organization.description = organization_data.get("description")
        # if organization_data.get("short_name"):
        #     organization.short_name = organization_data.get("short_name")
        # check_organization_exists(organization.short_name, organization.name, organization.id)
        session.add(organization)
    return organization


def delete_organization_view(organization_id):
    """
    租户管理-删除租户
    """
    from app.space.models import SpaceBasic

    require_platform_admin()
    force = request.args.get("force", False)
    with sqlalchemy_session() as session:
        organization = get_organization_orm(organization_id)
        spaces = session.query(SpaceBasic).filter(SpaceBasic.organization_id == organization_id).all()
        if not organization:
            raise NotFoundException(gettext("organization with id {} does not exists").format(organization_id))
        if not force and len(spaces) > 0:
            raise ConflictException(gettext("organization {} is being used by space").format(organization_id))
        # 默认租户不可删除
        if organization.short_name == "defaultorganization":
            raise ConflictException(gettext("default organization cant be deleted"))
        organization.deleted = True
        session.add(organization)
        return {}, 200


def users_with_organization_role_view(organization):
    with sqlalchemy_session() as session:
        name = request.args.get("name")
        organization_users = (
            session.query(OrganizationUserRelationship)
            .outerjoin(User, OrganizationUserRelationship.user_id == User.id)
            .filter(OrganizationUserRelationship.organization_id == organization.id)
        )
        if name:
            organization_users = organization_users.filter(User.username.ilike("%{}%".format(name.replace("%", "\%"))))
        organization_users = organization_users.all()
        users = []
        for organization_user in organization_users:
            user = organization_user.user
            # setattr(user, "organization_role", organization_user.role)
            users.append(user)
        return users


def add_or_update_organization_user_view(organization_id, user_id, sync_to_user_storage=True):
    require_organization_admin(organization_id)
    user_info, _ = UserSchema(only=("organization_role",)).load(request.get_json())
    organization_role = user_info.get("organization_role")
    organization_role = (
        organization_role
        if organization_role in (USER_ORGANIZATION_ROLE_ADMIN, USER_ORGANIZATION_ROLE_MEMBER)
        else USER_ORGANIZATION_ROLE_MEMBER
    )
    with sqlalchemy_session() as session:
        organization = get_organization_orm(organization_id)
        if not organization:
            raise NotFoundException(gettext("organization {} does not exists").format(organization_id))
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))

        if organization_role == USER_ORGANIZATION_ROLE_MEMBER:
            organization_user_admins = (
                session.query(OrganizationUserRelationship)
                .filter(
                    OrganizationUserRelationship.organization_id == organization.id,
                    OrganizationUserRelationship.role == USER_ORGANIZATION_ROLE_ADMIN,
                )
                .all()
            )
            if len(organization_user_admins) == 1 and organization_user_admins[0].user_id == user.id:
                raise ConflictException(gettext("error_organization_must_have_admin"))

        organization_user = (
            session.query(OrganizationUserRelationship)
            .filter(OrganizationUserRelationship.user_id == user.id)
            .filter(OrganizationUserRelationship.organization_id == organization.id)
            .first()
        )
        if not organization_user:
            organization_user = OrganizationUserRelationship(
                user_id=user.id, organization_id=organization.id, role=organization_role
            )
            session.add(organization_user)
        else:
            organization_user.role = organization_role
            session.add(organization_user)
        if sync_to_user_storage:
            user_storage_provider.sync_user_to_user_storage(user)
        session.flush()
        setattr(organization_user.user, "organization_role", organization_user.role)
    return UserSchema().dump(organization_user.user).data, 200


def list_organization_user_view(organization_id):
    require_organization_member(organization_id)
    organization = get_organization_orm(organization_id)
    if not organization:
        raise NotFoundException(gettext("organization {} does not exists").format(organization_id))
    return PaginationHandler(users_with_organization_role_view(organization))


def list_all_organization_user_view(organization_id):
    require_organization_member(organization_id)
    organization = get_organization_orm(organization_id)
    if not organization:
        raise NotFoundException(gettext("organization {} does not exists").format(organization_id))
    return users_with_organization_role_view(organization)



def add_organization_user_view(organization_id, user_id):
    """
    租户管理-添加用户到当前租户
    """
    # 当前只允许平台管理员操作, 后续租户有角色身份后可考虑放权限给相关租户
    require_platform_admin()
    with sqlalchemy_session() as session:
        organization = get_organization_orm(organization_id)
        if not organization:
            raise NotFoundException(gettext("organization {} does not exists").format(organization_id))
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))

        organization_user = (
            session.query(OrganizationUserRelationship)
            .filter(OrganizationUserRelationship.user_id == user.id)
            .filter(OrganizationUserRelationship.organization_id == organization.id)
            .first()
        )

        # 避免重复添加
        if not organization_user:
            organization_user = OrganizationUserRelationship(
                user_id=user.id, organization_id=organization.id, role=USER_ORGANIZATION_ROLE_MEMBER
            )
            session.add(organization_user)
        else:
            raise BadRequestException(gettext("repeat add"))
        session.flush()
    return OrganizationUserSchema().dump(organization_user.user).data, 200


def check_user_in_space(organization, user):
    # 检测用户在当前租户下是否在某个项目组下
    with sqlalchemy_session() as session:
        is_exists_tag = False
        spaces = session.query(Space).filter(Space.organization_id == organization.id).all()

        for space in spaces:
            users = set([])
            space_users = session.query(SpaceUserRelationship).filter(SpaceUserRelationship.space_id == space.id).all()
            for space_user in space_users:
                users.add(space_user.user_id)
            if user.id in users:
                is_exists_tag = True
                # 检测到一个项目组中存在即停止检测
                break
        return is_exists_tag


def remove_organization_user_view(organization_id, user_id):
    """
    租户管理-从当前租户下移除用户
    """
    # 局部导入, 解决包互导问题
    # from app.space.space import remove_space_user

    # 当前只允许平台管理员操作, 后续租户有角色身份后可考虑放权限给相关租户
    require_platform_admin()
    with sqlalchemy_session() as session:
        organization = get_organization_orm(organization_id)
        if not organization:
            raise NotFoundException(gettext("organization {} does not exists").format(organization_id))
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))
        # 当前用户若还在某个项目组, 则不允许直接移除
        if check_user_in_space(organization, user):
            raise NotFoundException(gettext("user has space in the organization"))
        organization_user = (
            session.query(OrganizationUserRelationship)
            .filter(OrganizationUserRelationship.user_id == user.id)
            .filter(OrganizationUserRelationship.organization_id == organization.id)
            .all()
        )
        for organization_user in organization_user:
            session.delete(organization_user)
        # # 同时将用户从项目组中移除
        # for space in organization.spaces:
        #     remove_space_user(space, user, sync_to_user_storage=False)
    return {}, 200


# def remove_organization_user_view(organization_id, user_id, sync_to_user_storage=True):
#     from app.space.space import remove_space_user
#     require_organization_admin(organization_id)
#     with sqlalchemy_session() as session:
#         organization = get_organization_orm(organization_id)
#         if not organization:
#             raise NotFoundException(gettext("organization {} does not exists").format(organization_id))
#         user = session.query(User).filter(User.id == user_id).first()
#         if not user:
#             raise NotFoundException(gettext("user {} does not exists").format(user_id))
#         organization_user = session.query(OrganizationUserRelationship).filter(
#             OrganizationUserRelationship.user_id == user.id).filter(
#             OrganizationUserRelationship.organization_id == organization.id
#         ).all()
#         for organization_user in organization_user:
#             session.delete(organization_user)
#         for space in organization.spaces:
#             remove_space_user(space, user)
#         if sync_to_user_storage:
#             user_storage_provider.sync_user_to_user_storage(user)
#     return {}, 200
