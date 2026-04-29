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
from .oauth2 import LoginSchema, SSOLoginSchema, login, sso_login, OpenLoginSchema, open_login, get_token, \
    get_user_tenant, oauth_user_bind_view, refresh_token_view
from .schema import TokenSchema, TokenUserinfoSchema, TokenResponseSchema, OAuthUserRelSchema, RefreshTokenSchema

auth_management = Blueprint("auth_management", __name__)

auth_management.add_url_rule(
    rule="/v1/login",
    endpoint="登录",
    view_func=ViewFuncWarpper(
        login,
        body=LoginSchema,
        description=u"登录",
        header=None,
        responses={
            "200": {
                "description": u"登录"
            },
            "400": {
                "description": ""
            }
        },
        tags=["OAuth2"],
    ),
    methods=["POST"]
)
auth_management.add_url_rule(
    rule="/v1/sso_login",
    view_func=ViewFuncWarpper(
        sso_login,
        body=SSOLoginSchema,
        header=None,
        description=u"SSO登录",
        responses={
            "200": {
                "description": u"登录"
            },
            "400": {
                "description": ""
            }
        },
        tags=["OAuth2"],
    ),
    methods=["POST"]
)

auth_management.add_url_rule(
    rule="/v1/openlogin",
    view_func=ViewFuncWarpper(
        open_login,
        body=OpenLoginSchema,
        header=None,
        description=u"微前端登录",
        responses={
            "200": {
                "description": u"登录"
            },
            "400": {
                "description": ""
            }
        },
        tags=["OAuth2"],
    ),
    methods=["POST"]
)


auth_management.add_url_rule(
    rule="/v1/get_token",
    view_func=ViewFuncWarpper(
        get_token,
        body=TokenSchema,
        header=None,
        description=u"oauth通过AuthenticatorCode 换取token",
        responses={
            "200": {
                "description": u"登录",
                "schema": TokenResponseSchema
            },
            "400": {
                "description": ""
            }
        },
        tags=["OAuth2"],
    ),
    methods=["POST"]
)

auth_management.add_url_rule(
    rule="/v1/oauth_user_bind",
    view_func=ViewFuncWarpper(
        oauth_user_bind_view,
        body=OAuthUserRelSchema,
        header=None,
        description=u"通过第三方登录的需要进行用户绑定",
        responses={
            "200": {
                "description": u"通过第三方登录的需要进行用户绑定",
                "schema": TokenResponseSchema
            },
            "400": {
                "description": ""
            }
        },
        tags=["OAuth2"],
    ),
    methods=["POST"]
)

auth_management.add_url_rule(
    rule="/v1/get_tenant_user",
    view_func=ViewFuncWarpper(
        get_user_tenant,
        description=u"token换取用户相关信息",
        responses={
            "200": {
                "description": u"token换取用户相关信息",
                "schema": TokenUserinfoSchema
            },
            "400": {
                "description": ""
            }
        },
        tags=["OAuth2"],
    ),
    methods=["GET"]
)

auth_management.add_url_rule(
    rule="/v1/refresh_token",
    view_func=ViewFuncWarpper(
        refresh_token_view,
        body=RefreshTokenSchema,
        header=None,
        description=u"oauth通过AuthenticatorCode 换取token",
        responses={
            "200": {
                "description": u"登录",
                "schema": TokenResponseSchema
            },
            "400": {
                "description": ""
            }
        },
        tags=["OAuth2"],
    ),
    methods=["POST"]
)