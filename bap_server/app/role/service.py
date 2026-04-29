#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/1/18 15:04
"""
from uuid import uuid4

from flask import request, g
from flask_babel import lazy_gettext as gettext

from app.auth.auth import require_login
from app.permission.models import Permission
from app.permission.schema import DirectorySchema, MenuSchema, ButtonSchema
from app.permission.service import PermissionType
from app.role.models import Role, RolePermission
from app.role.schema import RoleSchema
from app.space.models import SpaceUserRelationship
from app.storage.database import sqlalchemy_session
from app.user.models import USER_PLATFORM_ADMIN
from app.utils.api_exception import ConflictException, NotFoundException, BadRequestException
from app.utils.common import PaginationHandler

SPACE_ADMIN = "space_admin"
SPACE_MEMBER = "space_member"


def create_role(role_schema):
    """创建角色"""
    require_login()
    with sqlalchemy_session() as session:
        role_name = check_create_role(role_schema, session)
        role = Role(role_name=role_name, is_available=role_schema["is_available"], mode=role_schema.get("mode", ''))
        session.add(role)
        session.flush()
        save_role_permission(role.id, role_schema["permission_ids"], session)
        return RoleSchema().dump(role).data, 200


def check_create_role(role_schema, session):
    """参数检查"""
    if "role_name" not in role_schema:
        raise BadRequestException(gettext("role_name can't be None"))
    if "is_available" not in role_schema:
        raise BadRequestException(gettext("is_available can't be None"))
    if "permission_ids" not in role_schema:
        raise BadRequestException(gettext("permission_ids can't be None"))
    permission_ids = role_schema["permission_ids"]
    if not permission_ids:
        raise BadRequestException(gettext("permission_ids can't be Empty!"))
    role_name = role_schema["role_name"]
    role = session.query(Role).filter(Role.role_name == role_name).first()
    if role:
        raise ConflictException(gettext("role_name {} exist!").format(role_name))
    return role_name


def save_role_permission(role_id, permission_ids, session):
    """保存角色权限信息"""
    role_permission_list = list()
    for permission_id in permission_ids:
        role_permission_list.append(RolePermission(role_id=role_id, permission_id=permission_id))
    session.query(RolePermission).filter(RolePermission.role_id == role_id).delete()
    session.add_all(role_permission_list)
    session.flush()


def update_role(role_schema, role_id):
    """修改角色"""
    require_login()
    with sqlalchemy_session() as session:
        if role_id == 1:
            raise BadRequestException(gettext("can't update space_admin!"))
        if ("role_name" or "is_available" or "permission_ids") not in role_schema:
            raise BadRequestException(gettext("role_name, is_available and permission_ids can't be None"))
        permission_ids = role_schema["permission_ids"]
        if not permission_ids:
            raise ConflictException(gettext("permission_ids can't be empty!"))
        role = session.query(Role).filter(Role.id == role_id).first()
        if not role:
            raise NotFoundException(gettext("role {} not exists").format(role_id))
        role_name = role_schema["role_name"]
        role = session.query(Role).filter(Role.role_name == role_name, Role.id != role_id).first()
        if role:
            raise ConflictException(gettext("role_name {} already exists").format(role_name))
        role_dict = {
            "id": role_id,
            "role_name": role_name,
            "is_available": role_schema["is_available"],
            "mode": role_schema.get("mode", '')
        }
        session.query(Role).filter(Role.id == role_id).update(role_dict)
        save_role_permission(role_id, role_schema["permission_ids"], session)
        return RoleSchema().dump(role_dict).data


def delete_role(role_id):
    """删除"""
    require_login()
    # 检查是否为默认角色
    with sqlalchemy_session() as session:
        role = session.query(Role).filter(Role.id == role_id).first()
        if not role:
            raise NotFoundException(gettext("role is not exist!"))
        if role_id == "1" or role_id == "2":
            raise BadRequestException(gettext("can't delete default role!"))
        # 检查该角色是否正在被某个正常用户使用中
        space_user = session.query(SpaceUserRelationship).filter(
            SpaceUserRelationship.space_role_id == role_id
        ).first()
        if space_user:
            raise BadRequestException(gettext("the role is using and it can't be deleted"))
        session.query(Role).filter(Role.id == role_id).delete()
        session.query(RolePermission).filter(RolePermission.role_id == role_id).delete()
        return role_id


def list_role(paginated=True):
    """列出角色"""
    require_login()
    with sqlalchemy_session() as session:
        role_name = request.args.get("role_name")
        order_type = request.args.get("order_type")
        query = session.query(Role)
        if role_name:
            query = query.filter(Role.role_name.ilike("%{}%".format(role_name.replace("%", "\%"))))
        if order_type == "desc":
            query = query.order_by(Role.id.desc())
        if order_type == "asc":
            query = query.order_by(Role.id.asc())
        roles = query.all()
        if paginated:
            data = PaginationHandler(roles)
        else:
            data = roles.all()
        return data


def role_detail(role_id):
    """角色详情"""
    require_login()
    with sqlalchemy_session() as session:
        role = session.query(Role).get(role_id)
        if not role:
            raise BadRequestException(gettext("role {} not exists").format(role_id))
        permission_ids = session.query(RolePermission.permission_id).filter(RolePermission.role_id == role_id).all()
        role_detail_schema = RoleSchema(only=("id", "role_name", "is_available", "mode")).dump(role).data
        ids = []
        for permission_id in permission_ids:
            ids.append(permission_id[0])
        role_detail_schema["permission_ids"] = ids
        return role_detail_schema


def role_permissions(space_id):
    """根据角色id获取权限树"""
    require_login()
    user = g.user
    with sqlalchemy_session() as session:
        if user.platform_role == USER_PLATFORM_ADMIN:
            space_role_id = session.query(Role).filter(Role.role_code == SPACE_ADMIN).first().id
        else:
            # 查询角色
            if not space_id:
                raise BadRequestException(gettext("space_id can't be None"))
            space_user = (
                session.query(SpaceUserRelationship)
                .filter(SpaceUserRelationship.space_id == space_id, SpaceUserRelationship.user_id == user.id)
                .first()
            )
            if not space_user:
                raise BadRequestException(gettext("space {} user {} not exist").format(space_id, user.id))
            space_role_id = space_user.space_role_id
        if not space_role_id:
            return {"role_status": None, "permissions": []}
        role = session.query(Role).filter(Role.id == space_role_id).first()
        if not role:
            return {"role_status": None, "permissions": []}
        if not role.is_available:
            return {"role_status": role.is_available, "permissions": []}
        permissions = (
            session.query(Permission)
            .outerjoin(RolePermission, Permission.id == RolePermission.permission_id)
            .filter(RolePermission.role_id == space_role_id)
            .all()
        )
        directories = list(filter(lambda perm: perm.permission_type == PermissionType.dir, permissions))
        menus = list(filter(lambda perm: perm.permission_type == PermissionType.menu, permissions))
        buttons = list(filter(lambda perm: perm.permission_type == PermissionType.button, permissions))
        dir_schema = DirectorySchema(many=True).dump(directories).data
        for directory in dir_schema:
            dir_menus = list(filter(lambda perm: perm.parent_id == directory["id"], menus))
            menu_schema = MenuSchema(many=True).dump(dir_menus).data
            directory["menu"] = menu_schema
            for menu in menu_schema:
                menu_buttons = list(filter(lambda perm: perm.parent_id == menu["id"], buttons))
                button_schema = ButtonSchema(many=True).dump(menu_buttons).data
                menu["button"] = button_schema
                # 将文件管理系统的权限放到fileSystem.manage里面
                if menu['route_name'] == "FileManage":
                    for but in button_schema:
                        if but['access_code'] == "fileSystem.manage":
                            but['mode'] = role.mode

        return {"role_status": role.is_available, "permissions": dir_schema}


def update_space_admin():
    """更新租户管理员"""
    with sqlalchemy_session() as session:
        permissions = session.query(Permission).all()
        permission_ids = list(map(lambda perm: perm.id, permissions))
        space_admin = session.query(Role).filter(Role.role_code == "space_admin").first()
        if not space_admin:
            space_admin = Role(
                role_name="项目组管理员",
                role_code="space_admin",
                mode = "readwrite"
            )
            session.add(space_admin)
            session.flush()
        # 删除没在权限表中的关联数据
        old_permissions = session.query(RolePermission).all()
        role_permission_ids = list(map(lambda perm: perm.permission_id, old_permissions))

        # 不在权限树中的关联数据
        not_exist_perm_ids = list(filter(lambda perm_id: perm_id not in permission_ids, role_permission_ids))
        session.query(RolePermission).filter(RolePermission.permission_id.in_(not_exist_perm_ids)).delete(
            synchronize_session=False
        )

        # 权限树中新增且关联表中没有的
        new_permission_ids = list(filter(lambda perm_id: perm_id not in role_permission_ids, permission_ids))
        if not new_permission_ids:
            return
        role_permission_list = list()
        for permission_id in new_permission_ids:
            role_permission_list.append(RolePermission(role_id=space_admin.id, permission_id=permission_id))
        session.add_all(role_permission_list)
        session.flush()


def update_space_user_role(role_id, space_id, user_id):
    """更新租户下用户角色"""
    with sqlalchemy_session() as session:
        space_user = (
            session.query(SpaceUserRelationship)
            .filter(SpaceUserRelationship.space_id == space_id, SpaceUserRelationship.user_id == user_id)
            .first()
        )
        if not space_user:
            raise ConflictException(gettext("space {} user {} not exist").format(space_id, user_id))
        # 不能修改自己
        if space_user.user_id == g.user.id:
            raise BadRequestException(gettext("can' operation"))
        # 平台管理员才能修改租户管理员
        if space_user.space_role_id == 1 and g.user.platform_role != USER_PLATFORM_ADMIN:
            raise BadRequestException(gettext("no platform_admin role"))
        # 平台管理员才能提升租户管理员
        if role_id == 1 and g.user.platform_role != USER_PLATFORM_ADMIN:
            raise BadRequestException(gettext("no platform_admin role"))
        space_user.space_role_id = role_id
        session.add(space_user)
        session.flush()
        return {}


def list_all_role():
    """列出所有角色"""
    with sqlalchemy_session() as session:
        roles = session.query(Role).filter(Role.is_available).all()
        return roles
