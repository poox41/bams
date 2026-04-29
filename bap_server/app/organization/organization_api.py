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

from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper
from .organization import (
    add_organization_user_view,
    create_organizations_view,
    delete_organization_view,
    get_organization_view,
    list_organization_user_view,
    list_all_organization_user_view,
    list_organizations_view,
    remove_organization_user_view,
    update_organization_view,
    list_user_organizations_view,
)
from .schema import OrganizationSchema, OrganizationUserSchema

organization_management = Blueprint("organization_management", __name__)

organization_management.add_url_rule(
    rule="/v1/organizations",
    endpoint="list_organizations",
    view_func=ViewFuncWarpper(
        list_organizations_view,
        description="租户列表",
        responses={
            "200": {"schema": paginate_schema(OrganizationSchema), "opts": {"many": True}, "description": "租户信息"},
        },
        tags=["organizations"],
    ),
    methods=["GET"],
)

organization_management.add_url_rule(
    rule="/v1/organizations/spaces",
    endpoint="list_user_organizations",
    view_func=ViewFuncWarpper(
        list_user_organizations_view,
        description="获取用户所在的所有租户和项目组",
        responses={
            "200": {"schema": OrganizationSchema, "opts": {"many": True}, "description": "租户信息"},
        },
        tags=["organizations"],
    ),
    methods=["GET"],
)

organization_management.add_url_rule(
    rule="/v1/organizations",
    endpoint="create_organizations",
    view_func=ViewFuncWarpper(
        create_organizations_view,
        description="创建租户",
        body=OrganizationSchema,
        body_opts={"only": ("name", "description", "short_name")},
        responses={
            "201": {"schema": OrganizationSchema, "description": "修改成功"},
        },
        tags=[
            "organizations",
        ],
    ),
    methods=["POST"],
)

organization_management.add_url_rule(
    rule="/v1/organizations/<organization_id>",
    endpoint="get_organization",
    view_func=ViewFuncWarpper(
        get_organization_view,
        description="查询单个租户信息",
        responses={
            "200": {"schema": OrganizationSchema, "description": "租户信息"},
        },
        tags=["organizations"],
    ),
    methods=["GET"],
)

organization_management.add_url_rule(
    rule="/v1/organizations/<organization_id>",
    endpoint="update_organization",
    view_func=ViewFuncWarpper(
        update_organization_view,
        description="更新租户信息",
        body=OrganizationSchema,
        body_opts={"only": ("name", "description", "short_name")},
        responses={
            "200": {"schema": OrganizationSchema, "description": "修改成功"},
        },
        tags=[
            "organizations",
        ],
    ),
    methods=["PATCH"],
)

organization_management.add_url_rule(
    rule="/v1/organizations/<organization_id>",
    endpoint="delete_organization",
    view_func=ViewFuncWarpper(
        delete_organization_view,
        description="删除租户",
        responses={
            "200": {"description": "删除成功"},
        },
        tags=[
            "organizations",
        ],
    ),
    methods=["DELETE"],
)

organization_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/users",
    endpoint="list_organization_users",
    view_func=ViewFuncWarpper(
        list_organization_user_view,
        description="获取某个组织下的所有用户-分页",
        responses={
            "200": {
                "schema": paginate_schema(OrganizationUserSchema),
                "opts": {
                    "many": True,
                },
                "description": "组织下的所有用户信息",
            },
        },
        tags=[
            "organization",
            "user",
        ],
    ),
    methods=["GET"],
)

organization_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/users/<user_id>",
    endpoint="update_organization_user",
    view_func=ViewFuncWarpper(
        add_organization_user_view,
        description="添加用户到当前租户",
        responses={
            "200": {
                "schema": OrganizationUserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email", "organization_role")},
                "description": "组织下的所有用户信息",
            },
        },
        tags=[
            "organization",
            "user",
        ],
    ),
    methods=["PATCH"],
)

organization_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/users/<user_id>",
    endpoint="remove_organization_user",
    view_func=ViewFuncWarpper(
        remove_organization_user_view,
        description="为当前租户移除一个用户",
        responses={
            "200": {
                "schema": OrganizationUserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email")},
                "description": "组织下的所有用户信息",
            },
        },
        tags=[
            "organization",
            "user",
        ],
    ),
    methods=["DELETE"],
)

organization_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/users/all",
    endpoint="list_organization_users_all",
    view_func=ViewFuncWarpper(
        list_all_organization_user_view,
        description="获取某个组织下的所有用户-不分页",
        responses={
            "200": {
                "schema": OrganizationUserSchema,
                "opts": {
                    "many": True,
                },
                "description": "组织下的所有用户信息",
            },
        },
        tags=[
            "organization",
            "user",
        ],
    ),
    methods=["GET"],
)