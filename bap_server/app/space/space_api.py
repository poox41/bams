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

from app.space.schema import SpaceListSchema, SpaceSchema, SpaceListAllUserSchema, SpacePageListSchema
from app.user.schema import UserSchema
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper
from .space import (
    add_or_update_space_user_view,
    add_space_by_organization_id_view,
    add_space_view,
    delete_space_view,
    get_space_view,
    list_space_user_view,
    list_all_space_user_view,
    list_space_view,
    remove_space_user_view,
    update_space_view,
    update_space_user_role_view,
    page_list_space_view,
    remaining_resources,
    add_space_user_role_view,
)

from .space_new import (
    page_list_space_view_new,
    create_space_view,
    get_space_view_new,
    delete_space_view_new,
    update_space_view_new,
    list_space_user_view_new,
    add_space_user_role_view_new,
    remove_space_user_view_new,
    update_space_user_role_view_new,
)

space_management = Blueprint("space_management", __name__)

space_management.add_url_rule(
    rule="/v1/spaces",
    endpoint="list_spaces",
    view_func=ViewFuncWarpper(
        list_space_view,
        description="获取所有项目组",
        responses={"200": {"schema": SpaceListSchema, "opts": {"many": True}, "description": "项目组信息"}},
        tags=[
            "space",
        ],
    ),
    methods=["GET"],
)

space_management.add_url_rule(
    rule="/v1/spaces",
    endpoint="create_space",
    view_func=ViewFuncWarpper(
        add_space_view,
        description="创建一个租户",
        body=SpaceSchema,
        body_opts={
            "only": ("name", "description", "short_name", "organization_id", "cpu", "memory", "gpu", "task_count"),
            "partial": ("description",),
        },
        responses={
            "201": {"schema": SpaceSchema, "description": "创建成功"},
        },
        tags=[
            "space",
        ],
    ),
    methods=["POST"],
)

# space_management.add_url_rule(
#     rule="/v1/organizations/<organization_id>/spaces",
#     endpoint="list_space_by_organization_id",
#     view_func=ViewFuncWarpper(
#         list_space_by_organization_id_view,
#         description=u"获取当前租户下的所有项目组",
#         responses={"200": {"schema": SpaceListSchema, "opts": {"many": True}, "description": u"项目组信息"}},
#         tags=[
#             "organization",
#             "space",
#         ],
#     ),
#     methods=["GET"],
# )


space_management.add_url_rule(
    rule="/v1/spaces/<space_id>",
    endpoint="update_space",
    view_func=ViewFuncWarpper(
        update_space_view,
        description="更新一个租户",
        body=SpaceSchema,
        body_opts={
            "only": ("name", "description", "short_name", "organization_id", "cpu", "memory", "gpu", "task_count"),
            "partial": ("name", "description", "short_name", "organization_id", "cpu", "memory", "gpu", "task_count"),
        },
        responses={
            "200": {"schema": SpaceSchema, "description": "修改成功"},
        },
        tags=[
            "space",
        ],
    ),
    methods=["PUT"],
)

space_management.add_url_rule(
    rule="/v1/spaces/<space_id>",
    endpoint="get_space",
    view_func=ViewFuncWarpper(
        get_space_view,
        description="获取某个租户的信息",
        responses={
            "200": {"schema": SpaceSchema, "description": "项目组信息"},
        },
        tags=[
            "space",
        ],
    ),
    methods=["GET"],
)

space_management.add_url_rule(
    rule="/v1/spaces/<space_id>",
    endpoint="delete_space",
    view_func=ViewFuncWarpper(
        delete_space_view,
        description="删除某个租户",
        responses={
            "200": {"description": "删除成功"},
        },
        tags=[
            "space",
        ],
    ),
    methods=["DELETE"],
)

space_management.add_url_rule(
    rule="/v1/spaces/<space_id>/users",
    endpoint="list_space_users",
    view_func=ViewFuncWarpper(
        list_space_user_view,
        description="获取某个项目组下的所有用户",
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"many": True, "only": ("id", "username", "phone_number", "email", "space_role")},
                "description": "项目组下的所有用户信息",
            },
        },
        tags=[
            "space",
            "user",
        ],
    ),
    methods=["GET"],
)

space_management.add_url_rule(
    rule="/v1/spaces/users",
    endpoint="list_all_space_users",
    view_func=ViewFuncWarpper(
        list_all_space_user_view,
        description="获取所有项目组下的所有用户",
        responses={
            "200": {"schema": SpaceListAllUserSchema, "opts": {"many": True}, "description": "项目组下的所有用户信息"},
        },
        tags=[
            "space",
            "user",
        ],
    ),
    methods=["GET"],
)

space_management.add_url_rule(
    rule="/v1/spaces/<space_id>/users/<user_id>",
    endpoint="update_space_user",
    view_func=ViewFuncWarpper(
        add_or_update_space_user_view,
        description="更改某个项目组中某个用户的权限",
        body=UserSchema,
        body_opts={"only": ("space_role",)},
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email", "space_role")},
                "description": "项目组下的所有用户信息",
            },
        },
        tags=[
            "space",
            "user",
        ],
    ),
    methods=["PATCH"],
)

space_management.add_url_rule(
    rule="/v1/spaces/<space_id>/users/<user_id>",
    endpoint="remove_space_user_view",
    view_func=ViewFuncWarpper(
        remove_space_user_view,
        description="为某个项目组移除一个用户",
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email")},
                "description": "项目组下的所有用户信息",
            },
        },
        tags=[
            "space",
            "user",
        ],
        audit_log=True,
        check_perm={"router_name": "MembersManagement", "access_code": "member.manage"},
    ),
    methods=["DELETE"],
)

space_management.add_url_rule(
    rule="/v1/spaces/<space_id>/users/<user_id>/role",
    endpoint="update_space_user_role",
    view_func=ViewFuncWarpper(
        update_space_user_role_view,
        description="编辑成员角色",
        body=UserSchema,
        body_opts={"only": ("space_role_id",)},
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email", "space_role")},
                "description": "更改某个项目组中某个用户的角色",
            },
        },
        tags=[
            "space",
            "user",
        ],
        audit_log=True,
        check_perm={"router_name": "MembersManagement", "access_code": "member.manage"},
    ),
    methods=["PUT"],
)

space_management.add_url_rule(
    rule="/v1/spaces/<space_id>/users/<user_id>/role",
    endpoint="add_space_user_role",
    view_func=ViewFuncWarpper(
        add_space_user_role_view,
        description="添加成员到租户",
        body=UserSchema,
        body_opts={"only": ("space_role_id",)},
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email", "space_role")},
                "description": "添加成员到租户并且指定角色",
            },
        },
        tags=[
            "space",
            "user",
        ],
        audit_log=True,
        check_perm={"router_name": "MembersManagement", "access_code": "member.manage"},
    ),
    methods=["POST"],
)


space_management.add_url_rule(
    rule="/v1/space",
    endpoint="list_space",
    view_func=ViewFuncWarpper(
        page_list_space_view,
        description="分页获取租户",
        query=SpaceSchema,
        query_opts={"only": ("name", "limit", "page")},
        responses={
            "200": {"schema": paginate_schema(SpacePageListSchema), "opts": {"many": True}, "description": "项目组信息"}
        },
        tags=[
            "space",
        ],
    ),
    methods=["GET"],
)

# ------------------------------------------------------------------租户改造url-----------------------------------------
space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces",
    endpoint="list_organization_spaces",
    view_func=ViewFuncWarpper(
        page_list_space_view_new,
        description="分页获取租户下所有项目组",
        query=SpaceSchema,
        query_opts={"only": ("name", "limit", "page")},
        responses={
            "200": {"schema": paginate_schema(SpacePageListSchema), "opts": {"many": True}, "description": "项目组信息"}
        },
        tags=[
            "spaces",
        ],
    ),
    methods=["GET"],
)

space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces",
    endpoint="create_organization_spaces",
    view_func=ViewFuncWarpper(
        create_space_view,
        description="创建一个项目组",
        body=SpaceSchema,
        body_opts={
            "only": ("name", "description", "short_name", "cpu", "memory", "gpu", "task_count"),
            "partial": ("description",),
        },
        responses={
            "201": {"schema": SpaceSchema, "description": "创建成功"},
        },
        tags=[
            "space",
        ],
    ),
    methods=["POST"],
)

space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces/<space_id>",
    endpoint="get_organization_space",
    view_func=ViewFuncWarpper(
        get_space_view_new,
        description="获取项目组的信息",
        responses={
            "200": {"schema": SpaceSchema, "description": "项目组信息"},
        },
        tags=[
            "space",
        ],
    ),
    methods=["GET"],
)

space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces/<space_id>",
    endpoint="delete_organization_space",
    view_func=ViewFuncWarpper(
        delete_space_view_new,
        description="删除某个项目组",
        responses={
            "200": {"description": "删除成功"},
        },
        tags=[
            "space",
        ],
    ),
    methods=["DELETE"],
)

space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces/<space_id>",
    endpoint="update_organization_space",
    view_func=ViewFuncWarpper(
        update_space_view_new,
        description="更新项目组信息",
        body=SpaceSchema,
        body_opts={
            "only": ("name", "description", "short_name", "cpu", "memory", "gpu", "task_count"),
            "partial": ("name", "description", "short_name", "cpu", "memory", "gpu", "task_count"),
        },
        responses={
            "200": {"schema": SpaceSchema, "description": "修改成功"},
        },
        tags=[
            "space",
        ],
    ),
    methods=["PUT"],
)

space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces/<space_id>/users",
    endpoint="list_organization_space_users",
    view_func=ViewFuncWarpper(
        list_space_user_view_new,
        description="获取某个项目组下的所有用户",
        responses={
            "200": {
                "schema": paginate_schema(UserSchema),
                "opts": {"many": True, "exclude": "permission_ids"},
                "description": "项目组下的所有用户信息",
            },
        },
        tags=[
            "space",
            "user",
        ],
    ),
    methods=["GET"],
)

space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces/<space_id>/users/<user_id>/role",
    endpoint="add_organization_space_users_role",
    view_func=ViewFuncWarpper(
        add_space_user_role_view_new,
        description="添加成员到项目组",
        body=UserSchema,
        body_opts={"only": ("space_role_id",)},
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email", "space_role")},
                "description": "添加成员到租户并且指定角色",
            },
        },
        tags=[
            "space",
            "user",
        ],
        # audit_log=True,
        # check_perm={"router_name": "MembersManagement", "access_code": "member.manage"},
    ),
    methods=["POST"],
)

space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces/<space_id>/users/<user_id>",
    endpoint="remove_organization_space_users_role",
    view_func=ViewFuncWarpper(
        remove_space_user_view_new,
        description="项目组移除一个用户",
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email")},
                "description": "项目组下的所有用户信息",
            },
        },
        tags=[
            "space",
            "user",
        ],
        # audit_log=True,
        # check_perm={"router_name": "MembersManagement", "access_code": "member.manage"},
    ),
    methods=["DELETE"],
)

space_management.add_url_rule(
    rule="/v1/organizations/<organization_id>/spaces/<space_id>/users/<user_id>/role",
    endpoint="update_organization_space_users_role",
    view_func=ViewFuncWarpper(
        update_space_user_role_view_new,
        description="编辑项目组成员角色",
        body=UserSchema,
        body_opts={"only": ("space_role_id",)},
        responses={
            "200": {
                "schema": UserSchema,
                "opts": {"only": ("id", "username", "phone_number", "email", "space_role")},
                "description": "更改某个项目组中某个用户的角色",
            },
        },
        tags=[
            "space",
            "user",
        ],
        # audit_log=True,
        # check_perm={"router_name": "MembersManagement", "access_code": "member.manage"},
    ),
    methods=["PUT"],
)
# ------------------------------------------------------------------租户改造url-----------------------------------------

space_management.add_url_rule(
    rule="/v1/spaces/<space_id>/resources",
    endpoint="",
    view_func=ViewFuncWarpper(
        remaining_resources,
        description="获取当前租户剩余资源",
        responses={"200": {"description": "获取当前租户剩余资源"}},
        tags=[
            "space",
        ],
    ),
    methods=["GET"],
)
