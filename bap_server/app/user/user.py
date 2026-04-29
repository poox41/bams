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

import logging

from flask import g, request
from flask_babel import lazy_gettext as gettext
from werkzeug.security import check_password_hash

from app.auth.auth import require_login, require_platform_admin
from app.storage.database import sqlalchemy_session
from app.user.models import User, USER_PLATFORM_USER
from app.user.server import change_user_password, create_user, update_user
from app.utils.api_exception import InternalServerError, NotFoundException
from app.utils.common import PaginationHandler
from .schema import ChangePwdSchema, OAuth2UserSchema, UserCreateSchema, UserSchema

LOG = logging.getLogger(__name__)


def list_users_view():
    require_login()
    with sqlalchemy_session() as session:
        username = request.args.get("username")
        if username:
            users = session.query(User).filter(User.username.ilike("%{}%".format(username.replace("%", "\%")))).all()
        else:
            users = session.query(User).order_by(User.updated_at.desc()).all()
        q = PaginationHandler(users)
        return q


def list_users_view_all():
    require_login()
    with sqlalchemy_session() as session:
        username = request.args.get("username")
        users = session.query(User).filter(User.is_frozen.is_(False))
        if username:
            users = users.filter(User.username.ilike("%{}%".format(username.replace("%", "\%")))).all()
        else:
            users = users.order_by(User.updated_at.desc()).all()
        return users


def create_user_view():
    require_platform_admin()
    user_data, _ = UserCreateSchema().loads(request.get_data())
    user = create_user(
        user_data.get("id"),
        user_data.get("username"),
        user_data.get("password"),
        user_data.get("email"),
        user_data.get("phone_number", ""),
        user_data.get("platform_role"),
        user_data.get("company_name", ""),
    )
    return UserSchema().dump(user).data, 201


def change_password_view(user_id):
    require_login()
    password_data, _ = ChangePwdSchema().loads(request.get_data())
    old_password = password_data.get("old_password")
    new_password = password_data.get("new_password")

    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} doesn't already exists").format(user_id))
        if not check_password_hash(user.password, old_password):
            raise InternalServerError(gettext("old password for user doesn't match"))

    user = change_user_password(user, new_password)
    return UserSchema().dump(user).data, 200


def update_user_view(user_id):
    require_platform_admin()
    user_data, _ = UserSchema(
        only=("company_name", "email", "username", "phone_number", "is_frozen", "platform_role", "locale", "timezone")
    ).loads(request.get_data())
    user = update_user(user_id, user_data)
    return UserSchema().dump(user).data, 200


def get_current_user_view():
    require_login()
    user_id = g.user.id
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(gettext("user {} does not exists").format(user_id))
        oauth2_info_completed = True
        for attr in ("phone_number", "email", "username", "company_name"):
            if getattr(user, attr) is None:
                oauth2_info_completed = False
        user.oauth2_info_completed = oauth2_info_completed
        session.add(user)

        setattr(user, "oauth2_info_completed", oauth2_info_completed)
        setattr(user, "agreement", user.agreement)
        return OAuth2UserSchema().dump(user).data, 200


def update_current_user_view():
    require_login()
    user_data, _ = OAuth2UserSchema().loads(request.get_data())
    user_id = g.user.id
    user = update_user(
        user_id, user_data, ("phone_number", "email", "username", "company_name", "agreement", "locale", "timezone")
    )
    return OAuth2UserSchema().dump(user).data, 200
