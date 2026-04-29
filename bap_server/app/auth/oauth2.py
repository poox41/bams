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

import base64
import json
import logging
import time

import jwt
import requests
from flask import g, request
from flask_babel import lazy_gettext as gettext
from marshmallow import fields, Schema
from werkzeug.security import check_password_hash

import app.user.user_storage_provider_util as user_storage_provider_util
from app.auth.auth import require_space_member
from app.auth.models import OAuthUserRel, UserToken
from app.auth.oidc import get_oauth_user, OAuthContext, OAuthType, save_oauth_user
from app.auth.schema import OAuthUserRelSchema, RefreshTokenSchema, TokenSchema
from app.config.common import config
from app.organization.models import OrganizationUserRelationship
from app.organization.models import USER_ORGANIZATION_ROLE_ADMIN, USER_ORGANIZATION_ROLE_MEMBER
from app.settings.settings import enable_local_login
from app.sso.service import get_sso_identity_provider_by_name
from app.storage.database import sqlalchemy_session
from app.user.models import User, USER_PLATFORM_ADMIN
from app.utils.AESUtil import decrypt_oralce
from app.utils.api_exception import (
    BadRequestException,
    ForbiddenException,
    NotFoundException,
    UnAuthenticatedException,
)
from app.utils.restful_client import RestClient

LOG = logging.getLogger(__name__)


class LoginSchema(Schema):
    username = fields.String(required=True)
    password = fields.String(required=True)


class SSOLoginSchema(Schema):
    sso_token = fields.String(required=True)
    identity_provider_id = fields.String(required=True)


class OpenLoginSchema(Schema):
    username = fields.String(required=True)


TOKEN_SECRET_KEY = config.TOKEN_SECRET_KEY


class UserOAuth:
    """用户基础认证类。
    包括基础的平台用户OAuth认证逻辑，可继承后定制。
    """

    host = None
    auth = None
    timeout = None
    request_map = {
        "register": {
            "url": "",
            "method": requests.post,
        },
        "login": {
            "url": "",
            "method": requests.post,
        },
        "logout": {
            "url": "",
            "method": requests.post,
        },
        "get_user_info": {
            "url": "",
            "method": requests.get,
        },
        "get_access_token": {
            "url": "",
            "method": requests.get,
        },
        "get_user_token": {
            "url": "",
            "method": requests.get,
        },
    }

    def send_request(
            self, request_key, path_kwargs=None, form_data=None, json_data=None, params=None, headers=None, verify=False
    ):
        request = self.request_map[request_key]
        path_kwargs = {} if path_kwargs is None else path_kwargs
        return request["method"](
            url=request["url"].format(**path_kwargs),
            json=json_data,
            data=form_data,
            params=params,
            headers=headers,
            timeout=self.timeout,
            auth=self.auth,
            verify=verify,
        )

    def register(self, *args, **kwargs):
        return self.send_request(request_key="register", *args, **kwargs)

    def login(self, *args, **kwargs):
        return self.send_request(request_key="login", *args, **kwargs)

    def logout(self, *args, **kwargs):
        return self.send_request(request_key="logout", *args, **kwargs)

    def get_user_info(self, *args, **kwargs):
        return self.send_request(request_key="get_user_info", *args, **kwargs)

    def get_access_token(self, *args, **kwargs):
        return self.send_request(request_key="get_access_token", *args, **kwargs)

    def get_user_token(self, *args, **kwargs):
        return self.send_request(request_key="get_user_token", *args, **kwargs)


def sso_login():
    login_data, _ = SSOLoginSchema().loads(request.get_data())
    sso_token = login_data.get("sso_token")
    identity_provider_id = login_data.get("identity_provider_id")

    idp = get_sso_identity_provider_by_name(identity_provider_id)

    try:
        payload = jwt.decode(sso_token, idp.secret_key, algorithms=["HS256"])
    except:
        raise UnAuthenticatedException(gettext("sso token is not valid"))

    username = payload.get("username")
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.username == username).first()
        if not user:
            raise UnAuthenticatedException(gettext("user {} not found").format(username))
        if user.is_frozen:
            raise UnAuthenticatedException(gettext("error_user_is_frozen"))
    token = generate_user_token(user.id)
    return {"token": token}, 200


def login():
    login_data, _ = LoginSchema().loads(request.get_data())
    username = login_data.get("username")
    password = login_data.get("password")
    if not enable_local_login():
        raise BadRequestException(gettext("password auth not allow"))
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.username == username).first()
        if not user:
            raise NotFoundException(gettext("user {} not found").format(username))
        if user.is_frozen:
            raise ForbiddenException(gettext("error_user_is_frozen"))
        if not check_password_hash(user.password, password) and not user_storage_provider_util.check_user_password(
                user.name, password
        ):
            raise BadRequestException(gettext("password not match"))
        token = generate_user_token(user.id)

        # 用户登录后记录用户登录信息: token
        user_token = session.query(UserToken).filter(UserToken.user_id == user.id).first()
        if not user_token:
            user_token = UserToken(
                name=token,
                user_id=user.id,
                renewal_at=time.time(),
                expired_at=time.time() + config.MAX_EXPIRED_TIME,
            )
        else:
            user_token.name = token
            user_token.renewal_at = time.time()
            user_token.expired_at = time.time() + config.MAX_EXPIRED_TIME
        session.add(user_token)
        return {"token": token}, 200


def open_login():
    open_login_data, _ = OpenLoginSchema().loads(request.get_data())
    username = open_login_data.get("username")
    base64_decrypted = base64.decodebytes(username.encode(encoding="utf-8"))
    base64_json = json.loads(base64_decrypted)
    key = base64_json["iv"]
    password = base64_json["password"]
    name = decrypt_oralce(password, key)
    print(name)
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.username == name).first()
        if not user:
            raise NotFoundException(gettext("user {} not found").format(user))
        token = generate_user_token(user.id)
        return {"token": token, "username": name}, 200


def auto_renewal_token(user_id):
    """
    用户token自动续期
    """
    with sqlalchemy_session() as session:
        user_token = session.query(UserToken).filter(UserToken.user_id == user_id).first()
        if not user_token:
            raise ForbiddenException(gettext("token is not valid"))
        # 验证与上次续期时间是否超过最大值
        current_time = time.time()
        if (current_time - float(user_token.renewal_at)) > float(config.MAX_RENEWAL_TIME):
            return False
        # 验证最长有效时间是否在有效期内
        if (current_time - float(user_token.expired_at)) > float(config.MAX_EXPIRED_TIME):
            return False

        # 满足自动续期条件, 进行自动续期
        user_token.renewal_at = current_time
        user_token.expired_at = current_time + config.MAX_EXPIRED_TIME
        session.add(user_token)
        return True


def auth():
    auth_header = request.headers.get("Authorization", "")
    auth_header_type = request.headers.get("AuthorizationType", "")
    if auth_header.startswith("Bearer"):
        token_str = auth_header.lstrip("Bearer").strip()
        if auth_header_type == OAuthType.KeyCloak:
            oauth = OAuthContext().get_oauth(auth_header_type)
            oauth.do_check_token(token_str)

            oauth_userinfo = oauth.do_user_info_request(token_str)
            oauth_user_id = oauth_userinfo.get("sub")
            oauth_user_rel = get_oauth_user(oauth_user_id=oauth_user_id, oauth_type=auth_header_type)
            token_str = oauth_user_rel.local_token
            check_token(token_str, OAuthType.KeyCloak)
            return
        elif auth_header_type == OAuthType.OpenApi:  # 租户用户信息同步认证
            check_open_api_token(token_str)
            return
        elif auth_header_type == OAuthType.Holly:
            check_holly_api_token(token_str)
            return
        check_token(token_str)
        return
    elif auth_header.startswith("Basic"):
        base_auth_token_str = auth_header.lstrip("Basic").strip()
        try:
            payload = jwt.decode(base_auth_token_str, TOKEN_SECRET_KEY, algorithms=["HS256"])
        except Exception:
            raise UnAuthenticatedException(gettext("token is not valid"))
        user_id = payload.get("user_id")
        with sqlalchemy_session() as session:
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                raise UnAuthenticatedException(gettext("user {} not found").format(user_id))
            # from access_key get user rule
            g.user = user
            g.is_openapi_user = True
            space_id_check()
        return

    g.user = None


def check_token(token_str, oauth_type=None):
    try:
        payload = jwt.decode(token_str, TOKEN_SECRET_KEY, algorithms=["HS256"])
    except Exception as e:
        raise UnAuthenticatedException(gettext("token is not valid"))

    # token不再失效

    expired_at = payload.get("expired_at")
    user_id = payload.get("user_id")
    if not config.TOKEN_FOREVER:
        if expired_at < int(time.time()):
            renewal_result = auto_renewal_token(user_id)
            if not renewal_result:
                if oauth_type:
                    # 重新生成token
                    oauth_user = get_oauth_user(user_id=user_id, oauth_type=oauth_type)
                    oauth_user.local_token = generate_user_token(user_id)
                else:
                    raise UnAuthenticatedException(gettext("token has expired"))
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.id == user_id).first()

        if not user:
            raise UnAuthenticatedException(gettext("user {} not found").format(user_id))
        if not oauth_type and user.is_frozen:
            raise UnAuthenticatedException(gettext("user {} not found").format(user_id))
        g.user = user
        g.is_openapi_user = False
        space_id_check()


holly_rest_client = RestClient(config.HOLLY_AUTH_BASE_URL)


def check_holly_api_token(token: str):
    """
    检查idaas token
    """
    status, text = holly_rest_client.request_post("/sso/checkToken", {"token": token})
    if status and status > 300:
        LOG.warning("idaas check token result:{}", text)
        raise UnAuthenticatedException("token auth fail")
    mp = json.loads(text)
    user_id = mp["results"]["userId"]
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            LOG.warning("idaas user not find {}", user_id)
            raise UnAuthenticatedException("user not find")
        g.user = user
        g.is_openapi_user = True
        space_id_check()


def check_open_api_token(token: str):
    """
    检查open api是否正确,默认使用admin账号操作
    """

    if token and not token.isspace():
        if token != config.OPEN_API_DEFAULT_TOKEN:
            raise UnAuthenticatedException("open api is incorrect")
        with sqlalchemy_session() as session:
            user = session.query(User).filter(User.username == 'admin').first()
            if not user:
                raise UnAuthenticatedException("open api admin user not find")
            g.user = user
            g.is_openapi_user = True
            space_id_check()
    else:
        raise UnAuthenticatedException("open api is None")


def logout():
    oauth_type = request.headers.get("AuthorizationType", "")
    if oauth_type:
        oauth = OAuthContext().get_oauth(oauth_type)
        token_data, _ = RefreshTokenSchema().loads(request.get_data())
        oauth.do_logout(token_data["refresh_token"])


def generate_user_token(user_id):
    # 短时效token有效时长设置为1h
    payload = {"user_id": user_id, "expired_at": int(time.time()) + 3600}
    encoded = jwt.encode(payload, TOKEN_SECRET_KEY, algorithm="HS256")
    return encoded.decode("utf-8")  # transform bytes to string


def generate_user_openapi_token(user_id, access_key):
    payload = {"user_id": user_id, "access_key": access_key}
    encoded = jwt.encode(payload, TOKEN_SECRET_KEY, algorithm="HS256")
    return encoded.decode("utf-8")  # transform bytes to string


def space_id_check():
    space_id = request.view_args.get("space_id") if request.view_args else ""
    space_id = request.headers.get("AuthorizationSpace", space_id)
    if space_id:
        space = require_space_member(space_id)
        g.space = space
    else:
        g.space = None
    return


def get_token():
    token_data, _ = TokenSchema().loads(request.get_data())
    code = token_data["code"]
    redirect_uri = token_data["redirect_uri"]
    oauth_type = token_data["oauth_type"]
    # 换取access_code
    oauth = OAuthContext().get_oauth(oauth_type)
    token_info = oauth.do_token_request(redirect_uri=redirect_uri, code=code)
    return do_get_token(oauth, oauth_type, token_info)


def do_get_token(oauth, oauth_type, token_info):
    access_token = token_info.get("access_token")
    userinfo = oauth.do_user_info_request(access_token)
    oauth_user_id = userinfo.get("sub")
    oauth_user = get_oauth_user(oauth_user_id=oauth_user_id, oauth_type=oauth_type)
    if not oauth_user:
        oauth_user = OAuthUserRel()
    oauth_user.access_token = access_token
    oauth_user.refresh_token = token_info.get("refresh_token")
    oauth_user.expires_in = int(time.time()) + token_info.get("expires_in")
    oauth_user.refresh_expires_in = int(time.time()) + token_info.get("refresh_expires_in")
    oauth_user.token_type = token_info.get("token_type")
    oauth_user.id_token = token_info.get("id_token")
    if not oauth_user.oauth_user_id:
        oauth_user.oauth_user_id = oauth_user_id
        oauth_user.oauth_type = oauth_type
        save_oauth_user(oauth_user)
    if not oauth_user.user_id:
        return {
            "userinfo": userinfo,
            "access_token": access_token,
            "oauth_type": oauth_type,
            "refresh_token": oauth_user.refresh_token,
        }
    oauth_user.local_token = generate_user_token(user_id=oauth_user.user_id)
    save_oauth_user(oauth_user)
    return {
        "userinfo": None,
        "access_token": access_token,
        "oauth_type": oauth_type,
        "refresh_token": oauth_user.refresh_token,
    }


def refresh_token_view():
    token_data, _ = RefreshTokenSchema().loads(request.get_data())
    refresh_token = token_data["refresh_token"]
    oauth_type = token_data["oauth_type"]
    oauth = OAuthContext().get_oauth(oauth_type)
    token_info = oauth.do_refresh_token(refresh_token)
    return do_get_token(oauth, oauth_type, token_info)


def check_get_dap_user(username, password):
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.username == username).first()
        if not user:
            raise NotFoundException(gettext("user {} not found").format(username))
        if user.is_frozen:
            raise ForbiddenException(gettext("error_user_is_frozen"))
        if not check_password_hash(user.password, password):
            raise BadRequestException(gettext("password not match"))
        return user


def oauth_user_bind_view():
    oauth_user_rel, _ = OAuthUserRelSchema().loads(request.get_data())
    username = oauth_user_rel["username"]
    password = oauth_user_rel["password"]
    oauth_type = oauth_user_rel["oauth_type"]
    oauth_user_id = oauth_user_rel["oauth_user_id"]
    access_token = oauth_user_rel["access_token"]

    OAuthContext().get_oauth(oauth_type).do_check_token(access_token)
    user = check_get_dap_user(username, password)

    oauth_user = get_oauth_user(user_id=user.id, oauth_type=oauth_type)
    if oauth_user:
        raise BadRequestException(gettext("dap user already bind"))
    oauth_user = get_oauth_user(oauth_user_id=oauth_user_id, oauth_type=oauth_type)
    if oauth_user.user_id:
        raise BadRequestException(gettext("oauth user already bind"))

    oauth_user.user_id = user.id
    # 生成dap token
    oauth_user.local_token = generate_user_token(user_id=user.id)
    save_oauth_user(oauth_user)
    return {"access_token": access_token, "oauth_type": oauth_type}


def get_user_tenant():
    token = request.headers.get("Authorization").lstrip("Bearer").strip()
    oauth_type = request.headers.get("AuthorizationType")
    user_id = None
    if oauth_type:
        oauth = OAuthContext().get_oauth(oauth_type)
        oauth_userinfo = oauth.do_user_info_request(token)
        # 查询关联表
        user_rel = get_oauth_user(oauth_user_id=oauth_userinfo.get("sub"), oauth_type=oauth_type)
        # user_rel.user_id
        if not user_rel:
            raise NotFoundException(gettext("no user bind"))
        user_id = user_rel.user_id
    else:
        user_id = g.user.id
    with sqlalchemy_session() as session:
        user = session.query(User).filter(User.id == user_id).first()
        orgs = session.query(OrganizationUserRelationship).filter(OrganizationUserRelationship.user_id == user_id).all()
        tenant_list = list()

        if user.platform_role == USER_PLATFORM_ADMIN:
            tenant_role = USER_ORGANIZATION_ROLE_ADMIN
        else:
            tenant_role = USER_ORGANIZATION_ROLE_MEMBER
        for org in orgs:
            tenant = dict()
            tenant["name"] = org.organization.name
            tenant["id"] = org.organization.id
            tenant["description"] = org.organization.description
            tenant["short_name"] = org.organization.short_name
            tenant["tenant_role"] = tenant_role
            tenant_list.append(tenant)
        user_dict = dict()
        user_dict["id"] = user.id
        user_dict["username"] = user.username
        user_dict["email"] = user.email
        user_dict["platform_role"] = user.platform_role
        user_dict["enabled"] = user.enabled
        user_dict["updated_at"] = float(user.updated_at)
        user_dict["created_at"] = float(user.created_at)
        return {"userinfo": user_dict, "tenant_list": tenant_list}
