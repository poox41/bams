import json
import os

from requests.auth import AuthBase, HTTPBasicAuth
from requests.exceptions import HTTPError

from .base_client import Client, APIError

DOCKER_REGISTRY_URL = os.getenv("DOCKER_REGISTRY_URL", "https://registry-1.docker.io")
DOCKER_REGISTRY_AUTH_SERVER_URL = os.getenv("DOCKER_REGISTRY_AUTH_SERVER_URL", "https://auth.docker.io/token")

SCHEMA1_MEDIA_TYPE_MANIFEST = "application/vnd.docker.distribution.manifest.v1+json"
SCHEMA2_MEDIA_TYPE_MANIFEST = "application/vnd.docker.distribution.manifest.v2+json"


def get_registry_client(url, username=None, password=None, verify_ssl=False, headers=None):
    return Registry(url, username=username, password=password, verify_ssl=verify_ssl, headers=headers)


class BearerAuth(AuthBase):
    def __init__(self, token):
        self.token = token

    def __call__(self, req):
        req.headers["Authorization"] = "Bearer {}".format(self.token)
        return req


class RegistryError(APIError):
    def __init__(self, message, response, *args, **kwargs):
        # requests 1.2 supports response as a keyword argument, but
        # requests 1.1 doesn't
        super(RegistryError, self).__init__(message, response, *args, **kwargs)

        if response.content:
            try:
                errors = response.json().get("errors")
                if not errors or len(errors) == 0:
                    self.error_id = "Unknown error!"

                # For simplicity, we'll just include the first error.
                err = errors[0]
                self.error_id = err.get("code")
                self.explanation = err.get("message")
            except:
                pass


class Registry(Client):
    @staticmethod
    def replace_registry(url):
        if url == "https://registry-1.docker.io" or url == "http://registry-1.docker.io":
            return DOCKER_REGISTRY_URL
        return url

    @staticmethod
    def replace_auth_server(auth_server):
        if auth_server == "https://auth.docker.io/token":
            return DOCKER_REGISTRY_AUTH_SERVER_URL
        return auth_server

    def __init__(self, url, username=None, password=None, verify_ssl=False, headers=None):
        url = url.rstrip("/")
        if not (url.startswith("http://") or url.startswith("https://")):
            prefix = "https://" if verify_ssl else "http://"
            url = "".join((prefix, url))
        super(Registry, self).__init__(self.replace_registry(url), ca_cert=verify_ssl)

        self.username = username
        self.password = password

        self.headers = headers if headers else {}
        self._auth_realm = ""
        self._service = ""
        self._last_scope = ""

    def _raise_for_status(self, response):
        """
        Raises stored :class:`APIError`, if one occurred.
        :param response:
        :param explanation:
        :return: None
        """
        try:
            response.raise_for_status()
        except HTTPError as e:
            raise RegistryError(e, response)

    def _set_auth_info(self):
        """Set the auth info from the headers"""
        if self._auth_realm and self._service:
            return

        resp = self._head(self._url("/v2/"))

        if resp.status_code == 308:
            resp = self._head(resp.headers.get("Location"))
        while resp.status_code == 301:
            resp = self._head(resp.headers.get("Location"))
        # if status code is 200,
        if resp.status_code == 200:
            if resp.url == "https://www.docker.com/":
                self._auth_realm = "https://auth.docker.io/token"
                self._service = "registry.docker.io"
                self.base_url = resp.url
            return
        # if status code is not 401 or 200, raise
        if resp.status_code != 401:
            self._result(resp)

        scheme, params = resp.headers["Www-Authenticate"].split(None, 1)
        # assert (scheme == 'Bearer')
        info = {k: v.strip('"') for k, v in (i.split("=") for i in params.split(","))}

        params = {k: v for k, v in info.items() if k in ("service", "scope")}

        info["realm"] = self.replace_auth_server(info["realm"])
        self._auth_realm = info["realm"]
        self._service = params["service"]

    def _authenticate_for(self, scope=None):
        """Authenticate to satisfy the unauthorized response"""
        try:
            self._set_auth_info()
        except Exception as e:
            raise APIError(e, None)
        if not (self._auth_realm and self._service):
            return

        # Check scope == last_scope, if true, use the last-used token
        if self._last_scope == scope and self.auth:
            return

        auth = None
        if self.username and self.password:
            auth = HTTPBasicAuth(self.username, self.password)

        params = {"service": self._service}
        if scope:
            params.update(scope=scope)

        result = self._result(self._get(self._auth_realm, params=params, auth=auth))

        # Keep just the last-used token around, to prevent unnecessary
        # requests both with the registry and auth server.
        # It is yet to be seen how well this single-entry cache performs
        # across varying scopes of API calls.
        self._last_scope = scope
        self.auth = BearerAuth(result["token"])

    def get_catalog(self):
        path = "/v2/_catalog"
        scope = "registry:catalog:*"
        self._authenticate_for(scope)
        return self._result(
            self._get(
                self._url(path),
                # hotfix for registry /_catalog api
                params={"n": 65535},
            )
        )

    def get_manifest(self, name, ref, schema=SCHEMA1_MEDIA_TYPE_MANIFEST, pretty=False):
        is_schema2_result = lambda r: "history" not in r

        path = "/v2/{name}/manifests/{ref}".format(name=name, ref=ref)
        headers = {"Accept": schema}
        headers.update(self.headers)

        scope = "repository:{}:pull".format(name)
        self._authenticate_for(scope)
        result = self._result(self._get(self._url(path), headers=headers))

        if schema == SCHEMA2_MEDIA_TYPE_MANIFEST:
            return result if is_schema2_result(result) else {}

        if pretty:
            result["history"] = [json.loads(h["v1Compatibility"]) for h in result["history"]]
        return result

    def get_digest(self, name, ref):
        path = "/v2/{name}/manifests/{ref}".format(name=name, ref=ref)
        scope = "repository:{}:pull".format(name)
        self._authenticate_for(scope)

        headers = {"Accept": SCHEMA2_MEDIA_TYPE_MANIFEST}
        headers.update(self.headers)

        # for some registry(e.g. DaoHub) not support head method
        resp = self._get(self._url(path), headers=headers)
        if resp.status_code == 404:
            return None

        return resp.headers.get("Docker-Content-Digest")

    def list_tags(self, name, pretty=False):
        path = "/v2/{name}/tags/list".format(name=name)
        scope = "repository:{}:pull".format(name)
        self._authenticate_for(scope)
        if self.base_url and self.base_url == "https://www.docker.com/":
            result = self._result(self._get("https://index.docker.io" + path))
        else:
            result = self._result(self._get(self._url(path)))

        if pretty:
            result = result["tags"] if "tags" in result else []
            if not result:
                return []
            result.sort(key=lambda k: (k == "latest", k), reverse=True)
        return result

    def delete_tag_by_digest(self, name, digest):
        path = "/v2/{name}/manifests/{digest}".format(name=name, digest=digest)
        scope = "repository:{}:*".format(name)
        self._authenticate_for(scope)
        result = self._result(self._delete(self._url(path)), is_json=False)
        return result

    def set_tag(self, manifest, name, dst_tag):
        path = "/v2/{name}/manifests/{dst_tag}".format(name=name, dst_tag=dst_tag)
        scope = "repository:{}:pull,push".format(name)
        self._authenticate_for(scope)

        headers = {"Content-Type": SCHEMA2_MEDIA_TYPE_MANIFEST}
        headers.update(self.headers)

        return self._result(self._put(self._url(path), data=json.dumps(manifest), headers=headers), is_json=False)

    def api_test(self):
        path = "/v2/"
        self._authenticate_for()
        return self._result(self._get(self._url(path)))


if __name__ == '__main__':
    regCli=get_registry_client("https://host", "username", "password")
    resp=regCli.api_test()
    print(resp)
