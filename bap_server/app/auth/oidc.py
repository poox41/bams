import time

import requests

from app.auth.models import OAuthUserRel
from app.config.common import config
from app.models.base import LOG
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import BadRequestException, UnAuthenticatedException
from app.utils.enums import EnumType
from flask_babel import lazy_gettext as gettext


def save_oauth_user(oauth_user: OAuthUserRel):
    with sqlalchemy_session() as session:
        session.add(oauth_user)
        session.flush()


def get_oauth_user(oauth_user_id=None, user_id=None, oauth_type=None) -> OAuthUserRel:
    with sqlalchemy_session() as session:
        query = session.query(OAuthUserRel).filter(OAuthUserRel.oauth_type == oauth_type)
        if oauth_user_id:
            query = query.filter(OAuthUserRel.oauth_user_id == oauth_user_id)
        if user_id:
            query = query.filter(OAuthUserRel.user_id == user_id)
        return query.first()


class OAuthSuper:
    """"""

    def _get_result(self, response):
        if response.status_code >= 400:
            raise UnAuthenticatedException(gettext("{}").format(response.json()))
        try:
            LOG.debug(
                "call keycloak %s %s result: %s %s",
                response.request.method,
                response.url,
                response.status_code,
                response.text,
            )
            return response.json()
        except:
            LOG.error(
                "call keycloak %s %s error: %s %s",
                response.request.method,
                response.url,
                response.status_code,
                response.text,
            )
        return {}

    def do_token_request(self, redirect_uri, code) -> dict:
        pass

    def do_check_token(self, access_token):
        pass

    def do_user_info_request(self, access_token):
        pass

    def do_refresh_token(self, refresh_token):
        pass

    def do_logout(self, refresh_token):
        pass


class KeyCloakClient(OAuthSuper):
    def __init__(self):
        self.client_id = config.KEYCLOAK_CLIENT_ID
        self.authorization_endpoint = (
            f"{config.KEYCLOAK_BASE_URL}/realms/{config.KEYCLOAK_REALMS}/protocol/openid-connect/auth"
        )
        self.token_endpoint = (
            f"{config.KEYCLOAK_BASE_URL}/realms/{config.KEYCLOAK_REALMS}/protocol/openid-connect/token"
        )
        self.userinfo_endpoint = (
            f"{config.KEYCLOAK_BASE_URL}/realms/{config.KEYCLOAK_REALMS}/protocol/openid-connect/userinfo"
        )
        self.introspection_endpoint = (
            f"{config.KEYCLOAK_BASE_URL}/realms/{config.KEYCLOAK_REALMS}/protocol/openid-connect/token/introspect"
        )
        self.end_session_endpoint = (
            f"{config.KEYCLOAK_BASE_URL}/realms/{config.KEYCLOAK_REALMS}/protocol/openid-connect/logout"
        )
        self.client_secret = config.KEYCLOAK_CLIENT_SECRET

    def do_token_request(self, redirect_uri, code):
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        result = self._get_result(
            requests.post(
                self.token_endpoint,
                headers=headers,
                data={
                    "code": code,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "redirect_uri": redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
        )
        return result

    def do_check_token(self, access_token):
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        result = self._get_result(
            requests.post(
                self.introspection_endpoint,
                headers=headers,
                data={
                    "token": access_token,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
            )
        )
        if not result.get("active"):
            raise UnAuthenticatedException(gettext("access_token not active"))
        return result

    def do_user_info_request(self, access_token):
        # self.do_check_token(access_token)
        headers = {"Content-Type": "application/x-www-form-urlencoded", "Authorization": f"Bearer {access_token}"}
        result = self._get_result(requests.get(self.userinfo_endpoint, headers=headers))
        return result

    def do_refresh_token(self, refresh_token):
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        result = self._get_result(
            requests.post(
                self.token_endpoint,
                headers=headers,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                },
            )
        )
        return result

    def do_logout(self, refresh_token):
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        result = self._get_result(
            requests.post(
                self.end_session_endpoint,
                headers=headers,
                data={"client_id": self.client_id, "client_secret": self.client_secret, "refresh_token": refresh_token},
            )
        )
        return result


class OAuthType(EnumType):
    KeyCloak = ("KeyCloak", "KeyCloak的OAuth")
    OpenApi = ("OpenApi", "OpenApi 的oauth")
    Holly = ("Holly", "idaas的token")

oauth_strategy = dict()
oauth_strategy.setdefault(OAuthType.KeyCloak, KeyCloakClient())


class OAuthContext:
    """ """

    @staticmethod
    def get_oauth(oauth_type) -> OAuthSuper:
        return oauth_strategy.get(oauth_type)
