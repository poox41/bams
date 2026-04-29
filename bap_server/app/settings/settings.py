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
import time
from decimal import Decimal

from flask import request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import require_platform_admin
from app.config.common import config
from app.space.models import Space
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import BadRequestException
from app.settings.models import Settings
from app.settings.schema import SSOSettingSchema, SettingSchema


def get_settings():
    with sqlalchemy_session() as session:
        settings = session.query(Settings).filter().all()
    return settings


def get_settings_by_type(config_type):
    with sqlalchemy_session() as session:
        settings = session.query(Settings).filter(Settings.config_type == config_type).all()
    return settings


def get_setting_by_type_and_key(config_type, config_key) -> Settings:
    with sqlalchemy_session() as session:
        setting = (
            session.query(Settings)
            .filter(Settings.config_type == config_type, Settings.config_key == config_key)
            .first()
        )
    return setting


def get_setting_value_by_type_and_key(config_type, config_key):
    setting = get_setting_by_type_and_key(config_type, config_key)
    if setting:
        return setting.config_value
    return None


def create_or_update_setting(config_type, config_key, value):
    with sqlalchemy_session() as session:
        setting = get_setting_by_type_and_key(config_type, config_key)
        if not setting:
            setting = Settings(config_key=config_key, config_type=config_type)
        setting.config_value = value
        session.add(setting)
    return setting


def create_or_update_settings(config_type, data: dict):
    with sqlalchemy_session() as session:
        settings = []
        setting_dict = {}
        for key in data.keys():
            setting = get_setting_by_type_and_key(config_type, key)
            if not setting:
                setting = Settings(config_type=config_type, config_key=key)
            setting.config_value = data.get(key, "")
            session.add(setting)
            settings.append(setting)
            setting_dict[key] = setting.config_value
        return setting_dict


def valid_dict_schema(value, field_names):
    for field_name in field_names:
        if field_name not in value:
            raise BadRequestException(gettext("update setting need param: {}").format(field_name))


SYSTEM = "system"
SSO_SETTING_NAME = "sso"


def enable_local_login():
    value = get_sso_setting()
    return True if value and value.get("enable_local_login") else False


def get_sso_setting():
    value = get_setting_value_by_type_and_key(SSO_SETTING_NAME, "enable_local_login")
    if not value:
        value = {"enable_local_login": True}
    return {"enable_local_login": value}


def update_sso_setting():
    require_platform_admin()
    new_value, _ = SSOSettingSchema().load(request.get_json())
    setting = create_or_update_settings(SSO_SETTING_NAME, new_value)
    return setting


THEME_SETTING_NAME = "theme"


def get_value_from_settings_by_key(key, settings: list):
    if not settings:
        return None
    value = list(filter(lambda setting: setting.config_key == key, settings))
    if not value:
        return None
    return value[0].config_value


def get_theme_setting():
    settings = get_settings_by_type(THEME_SETTING_NAME) or {}

    return {
        "platform_name": get_value_from_settings_by_key("platform_name", settings),
        "logo": get_value_from_settings_by_key("logo", settings),
        "ico": get_value_from_settings_by_key("ico", settings),
        "header_color": get_value_from_settings_by_key("header_color", settings),
        "left_color": get_value_from_settings_by_key("left_color", settings),
        "show_child_system": get_value_from_settings_by_key("show_child_system", settings),
        "left_color_hover": get_value_from_settings_by_key("left_color_hover", settings),
    }


def update_theme_setting():
    require_platform_admin()
    new_value = request.get_json()
    setting_dict = create_or_update_settings(THEME_SETTING_NAME, new_value)
    return setting_dict


USER_STORAGE_PROVIDER_SETTING_NAME = "user_storage_provider"
USER_STORAGE_PROVIDER_TYPES_SETTING_NAME = "user_storage_provider_types"


def get_user_storage_provider():
    value = get_setting_value_by_type_and_key(SYSTEM, USER_STORAGE_PROVIDER_SETTING_NAME)
    if not value:
        value = {}
    return value


def update_user_storage_provider():
    import app.user.user_storage_provider_util as user_storage_provider_util

    require_platform_admin()
    new_value = request.get_json()
    if new_value.get("type") == "keycloak":
        valid_dict_schema(new_value, ["address", "username", "password", "sync_type", "auto_sync", "auto_sync_period"])
    else:
        raise BadRequestException(gettext("type must in (keycloak,ldap)"))
    user_storage_provider_util.get_storage_provider_client(new_value)
    setting = create_or_update_settings(USER_STORAGE_PROVIDER_SETTING_NAME, new_value)
    return setting


def delete_user_storage_provider():
    import app.user.user_storage_provider_util as user_storage_provider_util

    require_platform_admin()
    if get_user_storage_provider().get("type") == "keycloak":
        user_storage_provider_util.stop_sync_job()
    setting = create_or_update_settings(USER_STORAGE_PROVIDER_SETTING_NAME, {})
    return setting


def sync_user_from_user_storage_provider():
    import app.user.user_storage_provider_util as user_storage_provider_util

    result = {
        "duplicate_users": [],
        "replaced_users": [],
        "new_ldap_users": [],
        "conflict_users": [],
        "problem_users": [],
        "last_sync_time": time.time(),
    }
    require_platform_admin()
    user_storage_provider = get_user_storage_provider()
    if user_storage_provider.get("type") == "keycloak":
        result = user_storage_provider_util.sync_all_users_from_user_storage()
    return result


SYSTEM_PLUGIN_SETTING_NAME = "system"


def get_system_setting():
    settings = get_settings_by_type(SYSTEM_PLUGIN_SETTING_NAME)
    if not settings:
        settings = {"PLATFORM_HOST": config.PLATFORM_HOST}
    return settings


def update_system_setting():
    require_platform_admin()
    new_param = request.get_json()
    old_value = get_system_setting()
    new_value = {"PLATFORM_HOST": new_param.get("PLATFORM_HOST", old_value["PLATFORM_HOST"])}
    setting = create_or_update_settings(SYSTEM_PLUGIN_SETTING_NAME, new_value)
    return setting


def get_setting():
    config_type = request.args.get("config_type")
    config_key = request.args.get("config_key")
    return get_setting_by_type_and_key(config_type, config_key)


def add_setting():
    require_platform_admin()
    setting, _ = SettingSchema(only=("config_type", "config_key", "config_value", "desc")).load(request.get_json())
    create_or_update_setting(setting["config_type"], setting["config_key"], setting["config_value"])


def get_json_by_type():
    config_type = request.args.get("config_type")
    settings = get_settings_by_type(config_type)
    setting_json = dict()
    used_cpu, used_gpu, used_memory = get_resources_assigned_count()
    for setting in settings:
        if setting.config_type == "PLATFORM_RESOURCES":
            if setting.config_key == "CPU":
                setting.used_value = used_cpu
            elif setting.config_key == "GPU":
                setting.used_value = used_gpu
            elif setting.config_key == "MEMORY":
                setting.used_value = used_memory
            setting.used_value = (
                setting.used_value
                if Decimal(setting.used_value) < Decimal(setting.config_value)
                else setting.config_value
            )
        setting_json[setting.config_key] = (
            SettingSchema(only=("config_type", "config_key", "config_value", "desc", "used_value")).dump(setting).data
        )
    return {"settings": setting_json}


def get_settings_all():
    config_type = request.args.get("config_type")
    return get_settings_by_type(config_type)


def get_resources_assigned_count():
    """系统资源已分配数"""
    assigned_cpu = Decimal("0.00")
    assigned_gpu = Decimal("0")
    assigned_memory = Decimal("0.00")
    with sqlalchemy_session() as session:
        spaces = session.query(Space).all()
        for space in spaces:
            assigned_gpu += Decimal(space.gpu)
            assigned_cpu += Decimal(space.cpu)
            assigned_memory += Decimal(space.memory)
    return assigned_cpu.quantize(Decimal("0.00")), assigned_gpu, assigned_memory.quantize(Decimal("0.00"))


def update_used_value_by_type_key(config_type, config_key, use_value):
    setting = get_setting_by_type_and_key(config_type, config_key)
    setting.used_value = float(setting.used_value) + float(use_value)
    with sqlalchemy_session() as session:
        session.add(setting)


def get_login_setting():
    login_type = get_setting_by_type_and_key("LOGIN", "TYPE")
    return {
        "type": login_type.config_value,
        "base_url": config.KEYCLOAK_BASE_URL,
        "client_id": config.KEYCLOAK_CLIENT_ID,
        "realms": config.KEYCLOAK_REALMS,
    }
