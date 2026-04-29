#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/16 上午11:31
"""

import logging
from uuid import uuid4

from flask import request

from app.auth.auth import require_platform_admin
from app.storage.database import db, sqlalchemy_session
from app.utils.api_exception import ConflictException, NotFoundException
from .models import SSOIdentityProvider
from .schema import SSOIdentityProviderSchema

from flask_babel import Babel, lazy_gettext as gettext
LOG = logging.getLogger(__name__)


def get_sso_identity_provider(sso_identity_provider_id):
    return db.session.query(SSOIdentityProvider).filter(SSOIdentityProvider.id == sso_identity_provider_id).first()


def get_sso_identity_provider_by_name(name):
    return db.session.query(SSOIdentityProvider).filter(SSOIdentityProvider.name == name).first()


def check_sso_identity_provider_name_exists(name, exclude_sso_identity_provider_id=None):
    with sqlalchemy_session() as session:
        sso_identity_providers_query = session.query(SSOIdentityProvider).filter(
            SSOIdentityProvider.name == name
        )
        if exclude_sso_identity_provider_id:
            sso_identity_providers_query = sso_identity_providers_query.filter(
                SSOIdentityProvider.id != exclude_sso_identity_provider_id)
        sso_identity_providers = sso_identity_providers_query.first()
    return True if sso_identity_providers else False


def list_sso_identity_providers_view():
    sso_identity_providers = db.session.query(SSOIdentityProvider).filter().all()
    return sso_identity_providers


def get_sso_identity_provider_view(sso_identity_provider_id):
    require_platform_admin()
    sso_identity_provider = get_sso_identity_provider(sso_identity_provider_id)
    if not sso_identity_provider:
        raise NotFoundException(gettext("sso_identity_provider with id {sso_identity_provider_id} does not exists").format(sso_identity_provider_id=sso_identity_provider_id))
    return sso_identity_provider


def create_sso_identity_providers_view():
    require_platform_admin()
    sso_identity_provider_data, _ = SSOIdentityProviderSchema().load(request.get_json())
    with sqlalchemy_session() as session:
        sso_identity_provider = SSOIdentityProvider(
            name=sso_identity_provider_data.get("name"),
            description=sso_identity_provider_data.get("description"),
            login_url=sso_identity_provider_data.get("login_url"),
            secret_key=str(uuid4()).replace("-", "")
        )
        if check_sso_identity_provider_name_exists(sso_identity_provider.name):
            raise ConflictException(gettext("sso_identity_provider with id {sso_identity_provider_id} already existed").format(
                sso_identity_provider_id=sso_identity_provider.name))
        session.add(sso_identity_provider)
    return sso_identity_provider


def update_sso_identity_providers_view(sso_identity_provider_id):
    require_platform_admin()
    sso_identity_provider_data, _ = SSOIdentityProviderSchema().load(request.get_json())
    with sqlalchemy_session() as session:
        sso_identity_provider = get_sso_identity_provider(sso_identity_provider_id)
        sso_identity_provider.name = sso_identity_provider_data.get("name"),
        sso_identity_provider.description = sso_identity_provider_data.get("description"),
        sso_identity_provider.login_url = sso_identity_provider_data.get("login_url"),

        if not sso_identity_provider:
            raise NotFoundException(gettext("sso_identity_provider with id {sso_identity_provider_id} does not exists").format(sso_identity_provider_id=sso_identity_provider_id))
        session.add(sso_identity_provider)
    return sso_identity_provider


def delete_sso_identity_provider_view(sso_identity_provider_id):
    require_platform_admin()
    with sqlalchemy_session() as session:
        sso_identity_provider = get_sso_identity_provider(sso_identity_provider_id)
        if not sso_identity_provider:
            raise NotFoundException(gettext("sso_identity_provider with id {sso_identity_provider_id} does not exists").format(sso_identity_provider_id=sso_identity_provider_id))
        session.delete(sso_identity_provider)
