#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/8/24 上午11:46
"""
from flask import g, request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import require_login
from app.auth.oauth2 import generate_user_openapi_token
from app.storage.database import sqlalchemy_session
from app.user.models import UserApiToken
from app.utils.api_exception import NotFoundException
from .schema import OpenApiTokenSchema


def get_api_keys_view():
    require_login()
    user_id = g.user.id
    with sqlalchemy_session() as session:
        user_api_tokens = session.query(UserApiToken).filter(UserApiToken.user_id == user_id).all()
    for user_api_roken in user_api_tokens:
        setattr(user_api_roken, "secert_key", generate_user_openapi_token(user_id, user_api_roken.id))
    return user_api_tokens


def delete_api_key_view(api_key_id):
    require_login()
    user_id = g.user.id
    with sqlalchemy_session() as session:
        user_api_token = session.query(UserApiToken).filter(UserApiToken.user_id == user_id,
                                                            UserApiToken.id == api_key_id).first()
        if not user_api_token:
            raise NotFoundException(
                gettext("api token with id {api_key_id} does not exists").format(api_key_id=api_key_id))
        session.delete(user_api_token)


def create_user_api_keys_view(user, token_name):
    with sqlalchemy_session() as session:
        user_api_roken = UserApiToken(user_id=user.id, name=token_name)
        session.add(user_api_roken)
        session.flush()
    setattr(user_api_roken, "secert_key", generate_user_openapi_token(user.id, user_api_roken.id))
    return user_api_roken


def create_api_keys_view():
    require_login()
    user_api_roken_data, _ = OpenApiTokenSchema().loads(request.get_data())
    user_api_roken = create_user_api_keys_view(g.user, user_api_roken_data.get("name"))
    return user_api_roken
