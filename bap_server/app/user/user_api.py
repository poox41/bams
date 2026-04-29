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

from flask import Blueprint

from app.auth.oauth2 import logout
from app.auth.schema import RefreshTokenSchema
from app.organization.organization import list_user_organizations_view
from app.organization.schema import OrganizationWithRoleSchema
from app.space.schema import SpaceWithUserRoleSchema
from app.space.space import list_user_spaces_view, list_space_users_view
from app.user.api_key import create_api_keys_view, delete_api_key_view, get_api_keys_view
from app.utils.validator import ViewFuncWarpper
from app.user.schema import (
    OAuth2UserSchema,
    OpenApiTokenSchema,
    UserSchema,
    UserSearchQuerySchema,
    UserSpaceListFilterSchema,
    UserCreateSchema
)
from app.user.user import (
    change_password_view,
    create_user_view,
    get_current_user_view,
    list_users_view,
    update_current_user_view,
    update_user_view,
    list_users_view_all
)
from app.role.schema import RolePermissionQuerySchema, RoleSchema, RolePermissionsSchema
from app.role.view import role_permissions_view, update_space_user_role_view
from app.utils.common import paginate_schema

user_management = Blueprint("user_management", __name__)
user_management.add_url_rule(
    rule="/v1/users",
    endpoint="create_user",
    view_func=ViewFuncWarpper(
        create_user_view,
        description=u"创建用户",
        responses={"201": {"schema": UserSchema, "description": "用户信息"}},
        tags=["user"],
    ),
    methods=["POST"],
)

user_management.add_url_rule(
    rule="/v1/users/<user_id>",
    endpoint="更改用户密码",
    view_func=ViewFuncWarpper(
        change_password_view,
        description=u"更改用户密码",
        responses={"200": {"schema": UserSchema, "description": "用户信息"}},
        tags=["user"],
    ),
    methods=["POST"],
)

user_management.add_url_rule(
    rule="/v1/users/<user_id>",
    endpoint="update_user",
    view_func=ViewFuncWarpper(
        update_user_view,
        description=u"更新用户信息",
        body=UserSchema,
        body_opts={"only": ("is_frozen", "password"), "partial": ("is_frozen", "password")},
        responses={
            "200": {"schema": UserSchema, "opts": {"exclude": ("password", "space_role")}, "description": "用户信息"}
        },
        tags=["user"],
    ),
    methods=["PATCH"],
)

user_management.add_url_rule(
    rule="/v1/users",
    endpoint="list_users",
    view_func=ViewFuncWarpper(
        list_users_view,
        description=u"获取所有的用户信息-分页",
        query=UserSearchQuerySchema,
        responses={
            "200": {
                "schema": paginate_schema(UserSchema),
                "opts": {"many": True, "exclude": ("password", "space_role")},
                "description": "用户信息",
            }
        },
        tags=["user"],
    ),
    methods=["GET"],
)

user_management.add_url_rule(
    rule="/v1/users/all",
    endpoint="list_users_all",
    view_func=ViewFuncWarpper(
        list_users_view_all,
        description=u"获取所有的用户信息-不分页",
        query=UserSearchQuerySchema,
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"many": True, "exclude": ("password", "space_role")},
                "description": "用户信息",
            }
        },
        tags=["user"],
    ),
    methods=["GET"],
)

user_management.add_url_rule(
    rule="/v1/user/info",
    endpoint=u"获取当前登录的用户信息",
    view_func=ViewFuncWarpper(
        get_current_user_view,
        description=u"获取当前登录的用户信息",
        responses={
            "200": {
                "schema": OAuth2UserSchema,
                "opts": {
                    "only": (
                        "id",
                        "platform_role",
                        "phone_number",
                        "email",
                        "username",
                        "company_name",
                        "oauth2_info_completed",
                    )
                },
                "description": u"当前用户的信息",
            }
        },
        tags=["OAuth2", "user"],
    ),
    methods=["GET"],
)

user_management.add_url_rule(
    rule="/v1/user/info",
    endpoint=u"更新当前登陆的用户的信息",
    view_func=ViewFuncWarpper(
        update_current_user_view,
        description=u"更新当前登陆的用户的信息",
        body=OAuth2UserSchema,
        body_opts={
            "only": ("phone_number", "email", "username", "company_name", "agreement", "locale", "timezone"),
            "partial": ("phone_number", "email", "username", "company_name", "agreement", "locale", "timezone"),
        },
        responses={
            "200": {
                "schema": OAuth2UserSchema,
                "opts": {
                    "only": (
                        "id",
                        "phone_number",
                        "email",
                        "username",
                        "company_name",
                        "oauth2_info_completed",
                        "agreement",
                    )
                },
                "description": u"当前用户的信息",
            }
        },
        tags=["OAuth2", "user"],
    ),
    methods=["PATCH"],
)

user_management.add_url_rule(
    rule="/v1/logout",
    endpoint=u"登出当前的用户",
    view_func=ViewFuncWarpper(
        logout,
        body=RefreshTokenSchema,
        body_opts={"only": "refresh_token"},
        description=u"登出当前的用户",
        responses={"200": {"description": u"登出成功"}, "401": {"description": u"未认证"}},
        tags=["OAuth2", "user"],
    ),
    methods=["POST"],
)

user_management.add_url_rule(
    rule="/v1/user/apikeys",
    view_func=ViewFuncWarpper(
        create_api_keys_view,
        description=u"创建用户的api密钥",
        body=OpenApiTokenSchema,
        body_opts={"only": ("name",)},
        responses={"201": {"schema": OpenApiTokenSchema, "description": "api密钥信息"}},
        tags=["user"],
    ),
    methods=["POST"],
)
user_management.add_url_rule(
    rule="/v1/user/apikeys",
    view_func=ViewFuncWarpper(
        get_api_keys_view,
        description=u"获取用户的api密钥",
        responses={"200": {"schema": OpenApiTokenSchema, "opts": {"many": True}, "description": "用户信息"}},
        tags=["user"],
    ),
    methods=["GET"],
)
user_management.add_url_rule(
    rule="/v1/user/apikeys/<api_key_id>",
    view_func=ViewFuncWarpper(delete_api_key_view, description=u"删除用户的api密钥", tags=["user"]),
    methods=["DELETE"],
)
user_management.add_url_rule(
    rule="/v1/user/spaces",
    endpoint="list_user_spaces",
    view_func=ViewFuncWarpper(
        list_user_spaces_view,
        description=u"获取一个用户所在的所有项目组",
        query=UserSpaceListFilterSchema,
        responses={"200": {"schema": SpaceWithUserRoleSchema, "opts": {"many": True}, "description": u"用户所在的项目组列表"}},
        tags=["user", "space"],
    ),
    methods=["GET"],
)

user_management.add_url_rule(
    rule="/v1/user/organizations",
    endpoint="list_user_organizations",
    view_func=ViewFuncWarpper(
        list_user_organizations_view,
        description=u"获取一个用户所在的所有组织",
        query=UserSpaceListFilterSchema,
        responses={"200": {"schema": OrganizationWithRoleSchema, "opts": {"many": True}, "description": u"用户所在的项目组列表"}},
        tags=["user", "space"],
    ),
    methods=["GET"],
)


user_management.add_url_rule(
    rule="/v1/user/role/permissions",
    endpoint="list_user_role_permissions",
    view_func=ViewFuncWarpper(
        role_permissions_view,
        description=u"获取当前用户所在项目组下的角色权限",
        query=RolePermissionQuerySchema,
        query_opts={"only": ("space_id",)},
        responses={"200": {"schema": RolePermissionsSchema, "description": u"获取一个用户所在项目组下的角色权限"}},
        tags=["user", "space"],
    ),
    methods=["GET"],
)


user_management.add_url_rule(
    rule="/v1/space/<space_id>/user/<user_id>/role",
    endpoint="update_user_role",
    view_func=ViewFuncWarpper(
        update_space_user_role_view,
        description=u"修改一个用户所在项目组下的角色",
        body=RoleSchema,
        body_opts={"only": ("id",)},
        responses={"200": {"schema": UserSchema, "description": u"修改一个用户所在项目组下的角色"}},
        tags=["user", "space"],
        check_perm={"router_name": "MembersManagement", "access_code": "member.manage"},
    ),
    methods=["PUT"],
)


user_management.add_url_rule(
    rule="/v1/space/<space_id>/users",
    endpoint="list_space_users",
    view_func=ViewFuncWarpper(
        list_space_users_view,
        description=u"租户下的成员列表",
        query=UserSchema,
        query_opts={"only": ("username",)},
        responses={
            "200": {
                "schema": paginate_schema(UserSchema),
                "opts": {"many": True, "exclude": "permission_ids"},
                "description": u"租户下的成员列表",
            }
        },
        tags=["user", "space"],
        check_perm={"router_name": "MembersManagement", "access_code": "member.query"},
    ),
    methods=["GET"],
)
