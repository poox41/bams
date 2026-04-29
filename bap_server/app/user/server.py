#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/8/24 上午11:48
"""
import time, re
from uuid import uuid4

from flask import g
from flask_babel import lazy_gettext as gettext
from werkzeug.security import generate_password_hash

from app.auth.auth import get_current_user
from app.storage.database import sqlalchemy_session
from app.user.models import User, USER_PLATFORM_USER, USER_PLATFORM_ADMIN
import app.user.user_storage_provider_util as user_storage_provider
from app.utils.api_exception import ConflictException, NotFoundException, BadRequestException, ForbiddenException


def check_exist_user(user_id=None, username=None, phone_number=None, email=None, except_user=None):
    with sqlalchemy_session() as session:
        query = session.query(User)
        if except_user:
            query = query.filter(User.id != except_user.id)
        if user_id and query.filter(User.id == user_id).first():
            raise ConflictException(gettext("user already exists with id {user_id}").format(user_id=user_id))
        if username and query.filter(User.username == username).first():
            raise ConflictException(gettext("user already exists with username {username}").format(username=username))
        if email and (not re.search(r'^([a-zA-Z0-9_-])+@([a-zA-Z0-9_-])+(\.[a-zA-Z0-9_-])+', email)):
            raise ConflictException(gettext(" {} Not a valid email address").format(email))
        # if email and query.filter(User.email == email).first():
        #     raise ConflictException(gettext("user already exists with email {email}").format(email=email))
        if phone_number and query.filter(User.phone_number == phone_number).first():
            raise ConflictException(
                gettext("user already exists with phone_number {phone_number}".format(phone_number=phone_number)))
    return False


def get_user_by_id(user_id):
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))
    return user


def get_user(username):
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.username == username).first()
        return user


def create_user(id, username, password, email, phone_number='', role='platform_member', company_name='',
                registry_location='', is_frozen=False, locale=None, timezone=None, sync_to_user_storage=True,
                **user_data):
    with sqlalchemy_session() as session:
        check_exist_user(username=username, phone_number=phone_number, email=email)
        password_hash = generate_password_hash(password)
        user = User(
            email=email,
            username=username,
            password=password_hash,
            platform_role=role,
            phone_number=phone_number,
            company_name=company_name,
            registry_location=registry_location,
            is_frozen=is_frozen,
            locale=locale,
            timezone=timezone,
        )
        user.id = id if id else str(uuid4())
        for k, v in user_data.items():
            if hasattr(user, k):
                setattr(user, k, v)
        session.add(user)
        if sync_to_user_storage:
            user_storage_provider.sync_user_to_user_storage(user, password)
    return user


def change_user_password(user, new_password, sync_to_user_storage=True):
    with sqlalchemy_session() as session:
        user.password = generate_password_hash(new_password)
        session.add(user)
        if sync_to_user_storage:
            user_storage_provider.sync_user_to_user_storage(user, new_password)
    return user


def update_user(user_id, user_data, update_fields=None, sync_to_user_storage=True, **options):
    current_use = get_current_user()
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))
        check_exist_user(username=user_data.get("username", None), phone_number=user_data.get("phone_number", None),
                         email=user_data.get("email", None), except_user=user)
        if "platform_role" in user_data and user_data['platform_role'] == USER_PLATFORM_USER:
            platform_admins = session.query(User).filter(User.platform_role == USER_PLATFORM_ADMIN).limit(2).all()
            if len(platform_admins) == 1 and platform_admins[0].id == user.id:
                raise BadRequestException(gettext("error_platform_must_have_admin"))
        # 不能禁用自己
        if "is_frozen" in user_data and user_data['is_frozen'] and user_id == current_use.id:
            raise BadRequestException(gettext("you can not frozen yourself"))
        for k, v in user_data.items():
            if k not in ('password',) and hasattr(user, k) and (update_fields is None or k in update_fields):
                setattr(user, k, v)
        if user.agreement is True:
            user.agree_time = time.time()
        session.add(user)
        session.flush()
        if sync_to_user_storage:
            user_storage_provider.sync_user_to_user_storage(user)
    if hasattr(g, 'user') and g.user:
        g.user = user
    return user
