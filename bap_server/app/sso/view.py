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

from app.utils.validator import ViewFuncWarpper
from .schema import SSOIdentityProviderSchema
from .service import create_sso_identity_providers_view, delete_sso_identity_provider_view, \
    get_sso_identity_provider_view, list_sso_identity_providers_view, update_sso_identity_providers_view

sso_management = Blueprint("sso_management", __name__)

sso_management.add_url_rule(
    rule="/v1/settings/sso/identity-provider",
    view_func=ViewFuncWarpper(
        list_sso_identity_providers_view,
        description=u"获取第三方登录设置",
        responses={
            "200": {
                "schema": SSOIdentityProviderSchema,
                "opts": {"many": True, "exclude": ("secret_key",)},
                "description": u"第三方登录设置"
            },
        },
        tags=["sso", "settings", ]
    ),
    methods=["GET"]
)

sso_management.add_url_rule(
    rule="/v1/settings/sso/identity-provider",
    view_func=ViewFuncWarpper(
        create_sso_identity_providers_view,
        description=u"创建第三方登录设置",
        body=SSOIdentityProviderSchema,
        body_opts={"only": ("name", "description", "login_url")},
        responses={
            "201": {
                "schema": SSOIdentityProviderSchema,
                "description": u"SSO设置"
            },
        },
        tags=["sso", "settings", ]
    ),
    methods=["POST"]
)

sso_management.add_url_rule(
    rule="/v1/settings/sso/identity-provider/<sso_identity_provider_id>",
    view_func=ViewFuncWarpper(
        get_sso_identity_provider_view,
        description=u"获取第三方登录设置",
        responses={
            "200": {
                "schema": SSOIdentityProviderSchema,
                "description": u"第三方登录设置"
            },
        },
        tags=["sso", "settings", ]
    ),
    methods=["GET"]
)

sso_management.add_url_rule(
    rule="/v1/settings/sso/identity-provider/<sso_identity_provider_id>",
    view_func=ViewFuncWarpper(
        update_sso_identity_providers_view,
        description=u"更新第三方登录设置",
        body=SSOIdentityProviderSchema,
        body_opts={"only": ("name", "description", "login_url")},
        responses={
            "200": {
                "schema": SSOIdentityProviderSchema,
                "description": u"第三方登录设置"
            },
        },
        tags=["sso", "settings", ]
    ),
    methods=["PUT"]
)

sso_management.add_url_rule(
    rule="/v1/settings/sso/identity-provider/<sso_identity_provider_id>",
    view_func=ViewFuncWarpper(
        delete_sso_identity_provider_view,
        description=u"删除第三方登录设置",
        responses={
            "204": {
                "description": u"删除成功"
            },
        },
        tags=["sso", "settings", ]
    ),
    methods=["DELETE"]
)
