#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/8/16 下午8:00
"""
import logging
import time
from uuid import uuid4

from app.settings.settings import get_user_storage_provider
from app.user.schema import UserSchema
from app.user.user_storage_provider.keycloak import KeyCloakClient

LOG = logging.getLogger(__name__)


def get_storage_provider_client(config=None):
    if not config:
        config = get_user_storage_provider()
    if not config.get("type"):
        return None
    if config.get("type") == "keycloak":
        # 'address', 'username', 'password', 'sync_type', 'auto_sync', 'auto_sync_period'
        client = KeyCloakClient(
            config.get("address"), config.get("username"), config.get("password"), config.get("group_top", "")
        )
        client.valid()
    client.sync_type = config.get("sync_type")
    client.auto_sync = config.get("auto_sync")
    client.auto_sync_period = int(config.get("auto_sync_period"))
    return client


def sync_user_group_to_user_storage(user):
    from app.space.space import get_user_spaces

    client = get_storage_provider_client()
    if not client:
        LOG.debug("storage_provider_client not exist,no need sync user")
        return
    if client.sync_type != client.SYNC_TYPE_WRITABLE:
        LOG.debug("sync_type is not {},no need sync user".format(client.SYNC_TYPE_WRITABLE))
        return
    groups = []
    spaces = get_user_spaces(user)
    for space in spaces:
        # fixme: org, space sync
        client.create_or_update_group(
            {
                "name": space.name,
            }
        )
        groups.append(space.name)
    user_dict = UserSchema().loads(UserSchema().dumps(user).data).data
    client.update_or_create_user_group(user_dict, groups)


def sync_user_to_user_storage(user, password=None):
    """

    :param user:
    :param password: if not None,will update password to user_storage
    :return:
    """

    client = get_storage_provider_client()
    if not client:
        LOG.debug("storage_provider_client not exist,no need sync user")
        return
    if client.sync_type != client.SYNC_TYPE_WRITABLE:
        LOG.debug("sync_type is not {},no need sync user".format(client.SYNC_TYPE_WRITABLE))
        return
    user_dict = UserSchema().loads(UserSchema().dumps(user).data).data
    client.update_or_create_user(user_dict)
    sync_user_group_to_user_storage(user)
    if password:
        client.update_user_password(user.username, password)


def _sync_group_from_user_storage(group_data):
    # tenant,space,team=group_data.get('path').split('/')
    # TODO update group space,tenant
    pass


def sync_all_groups_from_user_storage():
    client = get_storage_provider_client()
    if not client:
        LOG.debug("storage_provider_client not exist,no need sync user")
        return
    for group_data in client.get_generator_groups():
        _sync_group_from_user_storage(group_data)


def _sync_group_with_user_from_user_storage(user_data):
    client = get_storage_provider_client()
    if not client:
        LOG.debug("storage_provider_client not exist,no need sync user")
        return
    for group_data in client.get_groups_of_user(user_data.get("username")):
        _sync_group_from_user_storage(group_data)
        # TODO update user space mapping


def _sync_user_from_user_storage(user_data, result):
    from app.user.server import get_user, create_user, update_user

    existed_user = get_user(user_data.get("username"))
    try:
        if existed_user:
            update_user(existed_user.id, user_data, sync_to_user_storage=False)
            if result and "replaced_users" in result:
                result["replaced_users"].append(user_data.get("username"))
        else:
            user_data["password"] = str(uuid4())
            create_user(sync_to_user_storage=False, **user_data)
            if result and "replaced_users" in result:
                result["new_ldap_users"].append(user_data.get("username"))

        _sync_group_with_user_from_user_storage(user_data)
    except Exception as e:
        LOG.exception("sync user %s error: %s", user_data.get("username"), e)
        if result and "problem_users" in result:
            result["problem_users"].append(user_data.get("username"))


def sync_all_users_from_user_storage():
    result = {
        "duplicate_users": [],
        "replaced_users": [],
        "new_ldap_users": [],
        "conflict_users": [],
        "problem_users": [],
        "last_sync_time": time.time(),
    }
    client = get_storage_provider_client()
    if not client:
        LOG.debug("storage_provider_client not exist,no need sync user")
        return result
    for user_data in client.get_generator_users():
        user_data["registry_location"] = client.type
        _sync_user_from_user_storage(user_data, result)
    # TODO delete all user with registry_location=client.type ans uptime >today
    LOG.info("sync_all_users_from_user_storage result: %s", result)
    return result


def check_user_password(username, password):
    client = get_storage_provider_client()
    if not client:
        LOG.debug("storage_provider_client not exist,no need sync user")
        return False
    if not client:
        LOG.debug("storage_provider_client not exist,no need sync user")
        return
    return client.check_user_password(username, password)


def start_sync_job():
    pass


def stop_sync_job():
    pass
