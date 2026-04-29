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

from flask import g, request
from flask_babel import lazy_gettext as gettext

from app.organization.models import (
    OrganizationUserRelationship,
    USER_ORGANIZATION_ROLE_ADMIN,
    USER_ORGANIZATION_ROLE_MEMBER,
)
from app.permission.models import Permission
from app.permission.service import PermissionType
from app.role.models import Role, RolePermission
from app.space.models import Space, SpaceUserRelationship, USER_SPACE_ROLE_ADMIN, USER_SPACE_ROLE_MEMBER
from app.storage.database import sqlalchemy_session
from app.user.models import USER_PLATFORM_ADMIN
from app.utils.api_exception import UnAuthenticatedException, ForbiddenException, NotFoundException


def check_permission(route_name: str, access_code: str):
    if not (route_name or access_code):
        raise ForbiddenException(gettext("can' request"))
    require_login()
    space = g.space
    user = g.user
    if user and user.platform_role == USER_PLATFORM_ADMIN:
        return
    with sqlalchemy_session() as session:
        if not space:
            raise ForbiddenException(gettext("can' request"))
        # 先查角色
        space_user = (
            session.query(SpaceUserRelationship)
            .filter(SpaceUserRelationship.space_id == space.id, SpaceUserRelationship.user_id == user.id)
            .first()
        )
        if not (space_user or space_user.space_role_id):
            raise ForbiddenException(gettext("can' request"))
        permissions = (
            session.query(Permission)
            .outerjoin(RolePermission, RolePermission.permission_id == Permission.id)
            .filter(
                RolePermission.role_id == space_user.space_role_id,
                Permission.permission_type == PermissionType.button,
            )
            .all()
        )
        permission = list(filter(lambda p: p.route_name == route_name and p.access_code == access_code, permissions))
        if not permission:
            raise ForbiddenException(gettext("can' request"))


def get_current_user():
    if not hasattr(g, "user") or g.user is None:
        return None
    return g.user


def require_login():
    if not hasattr(g, "user") or g.user is None:
        raise UnAuthenticatedException(gettext("need auth token"))
    auth_header_type = request.headers.get("AuthorizationType", "")
    if not auth_header_type and g.user.is_frozen:
        raise ForbiddenException(gettext("error_user_is_frozen"))
    # openapi user just allow to access '/openapi/xxx'
    # if g.is_openapi_user:
    #     if "/openapi/" not in request.path:
    #         raise ForbiddenException(gettext("you have no access to api {path}".format(path=request.path)))


def require_space_member(space_id):
    require_login()
    with sqlalchemy_session() as session:
        user = g.user
        session.add(user)
        rlship = (
            session.query(SpaceUserRelationship)
            .filter(SpaceUserRelationship.user_id == user.id)
            .filter(SpaceUserRelationship.space_id == space_id)
            .first()
        )
        if rlship and (rlship.role == USER_SPACE_ROLE_ADMIN or rlship.role == USER_SPACE_ROLE_MEMBER):
            return rlship.space
    return require_organization_admin_with_space_id(space_id)


def require_space_admin(space_id):
    require_login()
    with sqlalchemy_session() as session:
        user = g.user
        session.add(user)
        if user.platform_role == USER_PLATFORM_ADMIN:
            return
        rlship = (
            session.query(SpaceUserRelationship)
            .filter(SpaceUserRelationship.user_id == user.id)
            .filter(SpaceUserRelationship.space_id == space_id)
            .first()
        )
        if not rlship:
            raise ForbiddenException(gettext("you have no space_admin role to space"))
        space_role_id = rlship.space_role_id
        if not space_role_id:
            return ForbiddenException(gettext("you have no space_admin role to space"))
        space_role = session.query(Role).filter(Role.id == space_role_id).first()
        if space_role and space_role.role_code == USER_SPACE_ROLE_ADMIN:
            return
        return require_organization_admin_with_space_id(space_id)


def require_organization_admin_with_space_id(space_id):
    require_login()
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space does not exists"))
        require_organization_admin(space.organization_id)
        return space


def require_organization_member_with_space_id(space_id):
    require_login()
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space {space_name} does not exists").format(space_id=space.name))
        return require_organization_member(space.organization_id)


def require_organization_member(organization_id):
    require_login()
    with sqlalchemy_session() as session:
        user = g.user
        session.add(user)
        rlship = (
            session.query(OrganizationUserRelationship)
            .filter(OrganizationUserRelationship.user_id == user.id)
            .filter(OrganizationUserRelationship.organization_id == organization_id)
            .first()
        )
        if rlship and (rlship.role == USER_ORGANIZATION_ROLE_ADMIN or rlship.role == USER_ORGANIZATION_ROLE_MEMBER):
            return
        return require_platform_admin()
    raise ForbiddenException(gettext("you have no admin access to organization"))


def require_organization_admin(organization_id):
    require_login()
    with sqlalchemy_session() as session:
        user = g.user
        session.add(user)
        rlship = (
            session.query(OrganizationUserRelationship)
            .filter(OrganizationUserRelationship.user_id == user.id)
            .filter(OrganizationUserRelationship.organization_id == organization_id)
            .first()
        )
        if rlship and rlship.role == USER_ORGANIZATION_ROLE_ADMIN:
            return
        return require_platform_admin()
    raise ForbiddenException(gettext("you have no admin access to organization"))


def require_platform_admin():
    require_login()
    if g.user.platform_role == USER_PLATFORM_ADMIN:
        return
    raise ForbiddenException(gettext("you have no admin access to platform"))
