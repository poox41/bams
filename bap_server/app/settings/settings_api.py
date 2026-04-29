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
from .schema import SSOSettingSchema, SettingSchema, SettingsSchema
from .settings import (
    delete_user_storage_provider,
    get_sso_setting,
    get_system_setting,
    get_theme_setting,
    get_user_storage_provider,
    sync_user_from_user_storage_provider,
    update_sso_setting,
    update_system_setting,
    update_theme_setting,
    update_user_storage_provider,
    get_setting,
    add_setting,
    get_json_by_type, get_settings_all, get_login_setting,
)

settings_management = Blueprint("settings", __name__)

settings_management.add_url_rule(
    rule="/v1/settings/sso",
    view_func=ViewFuncWarpper(
        get_sso_setting,
        description=u"获取SSO设置",
        responses={
            "200": {"schema": SSOSettingSchema, "description": u"SSO设置"},
        },
        tags=[
            "sso",
            "settings",
        ],
    ),
    methods=["GET"],
)

settings_management.add_url_rule(
    rule="/v1/settings/sso",
    view_func=ViewFuncWarpper(
        update_sso_setting,
        description=u"更新SSO设置",
        body=SSOSettingSchema,
        responses={
            "200": {"schema": SSOSettingSchema, "description": u"SSO设置"},
        },
        tags=[
            "sso",
            "settings",
        ],
    ),
    methods=["PUT"],
)

settings_management.add_url_rule(
    rule="/v1/settings/theme",
    view_func=ViewFuncWarpper(
        get_theme_setting,
        header=None,
        description=u"获取主题设置",
        responses={
            "200": {"description": u"主题设置"},
        },
        tags=[
            "theme",
            "settings",
        ],
    ),
    methods=["GET"],
)

settings_management.add_url_rule(
    rule="/v1/settings/theme",
    view_func=ViewFuncWarpper(
        update_theme_setting,
        description=u"更新主题设置",
        responses={
            "200": {"description": u"主题设置"},
        },
        tags=[
            "theme",
            "settings",
        ],
    ),
    methods=["PUT"],
)

settings_management.add_url_rule(
    rule="/v1/settings/user_storage_provider",
    view_func=ViewFuncWarpper(
        get_user_storage_provider,
        description=u"获取用户存储提供者",
        responses={
            "200": {"description": u"用户存储提供者信息"},
        },
        tags=[
            "user_storage_provider",
            "settings",
        ],
    ),
    methods=["GET"],
)

settings_management.add_url_rule(
    rule="/v1/settings/user_storage_provider",
    view_func=ViewFuncWarpper(
        update_user_storage_provider,
        description=u"更新用户存储提供者",
        responses={
            "200": {"description": u"用户存储提供者信息"},
        },
        tags=[
            "user_storage_provider",
            "settings",
        ],
    ),
    methods=["PUT"],
)

settings_management.add_url_rule(
    rule="/v1/settings/user_storage_provider",
    view_func=ViewFuncWarpper(
        delete_user_storage_provider,
        description=u"更新用户存储提供者",
        responses={
            "200": {"description": u"用户存储提供者信息"},
        },
        tags=[
            "user_storage_provider",
            "settings",
        ],
    ),
    methods=["DELETE"],
)
settings_management.add_url_rule(
    rule="/v1/settings/user_storage_provider/sync",
    view_func=ViewFuncWarpper(
        sync_user_from_user_storage_provider,
        description=u"同步用户从用户存储提供者",
        responses={
            "200": {"description": u"同步结果信息"},
        },
        tags=[
            "user_storage_provider",
            "settings",
        ],
    ),
    methods=["POST"],
)

settings_management.add_url_rule(
    rule="/v1/settings/system",
    view_func=ViewFuncWarpper(
        get_system_setting,
        description=u"获取系统设置",
        responses={
            "200": {"description": u"系统设置"},
        },
        tags=[
            "system",
            "settings",
        ],
    ),
    methods=["GET"],
)

settings_management.add_url_rule(
    rule="/v1/settings/system",
    view_func=ViewFuncWarpper(
        update_system_setting,
        description=u"更新系统设置",
        responses={
            "200": {"description": u"系统设置"},
        },
        tags=[
            "system",
            "settings",
        ],
    ),
    methods=["PUT"],
)

settings_management.add_url_rule(
    rule="/v1/setting",
    view_func=ViewFuncWarpper(
        get_setting,
        description=u"获取配置项",
        query=SettingSchema,
        query_opts={"only": ("config_type", "config_key")},
        responses={
            "200": {"schema": SettingSchema, "description": u"获取配置项"},
        },
        tags=[
            "settings",
        ],
    ),
    methods=["GET"],
)

settings_management.add_url_rule(
    rule="/v1/setting",
    view_func=ViewFuncWarpper(
        add_setting,
        description=u"新增设置",
        body=SettingSchema,
        body_opts={
            "only": (
                "config_type",
                "config_key",
                "config_value",
                "desc",
            )
        },
        responses={
            "200": {"description": u"新增设置成功"},
        },
        tags=[
            "settings",
        ],
    ),
    methods=["POST"],
)


settings_management.add_url_rule(
    rule="/v1/settings",
    view_func=ViewFuncWarpper(
        get_json_by_type,
        description=u"通过类型获取该类型下的配置项",
        query=SettingSchema,
        query_opts={"only": "config_type"},
        responses={
            "200": {"schema": SettingsSchema, "description": u"获取配置项"},
        },
        tags=[
            "settings",
        ],
    ),
    methods=["GET"],
)

settings_management.add_url_rule(
    rule="/v1/settings/all",
    view_func=ViewFuncWarpper(
        get_settings_all,
        description=u"通过类型获取该类型下的配置项",
        query=SettingSchema,
        query_opts={"only": "config_type"},
        responses={
            "200": {"schema": SettingSchema, "description": u"获取配置项", "opts": {"many": True}},
        },
        tags=[
            "settings",
        ],
    ),
    methods=["GET"],
)

settings_management.add_url_rule(
    rule="/v1/settings/login_type",
    view_func=ViewFuncWarpper(
        get_login_setting,
        description=u"获取登录方式",
        header=None,
        responses={
            "200": {"description": u"获取登录方式"},
        },
        tags=[
            "settings",
        ],
    ),
    methods=["GET"],
)
