#!/usr/local/bin/python3.6
# encoding: utf-8

import json
import logging

import requests
import requests.exceptions
from flask_babel import lazy_gettext as gettext

from app.utils.api_exception import InternalServerError

LOG = logging.getLogger(__name__)

DEFAULT_TIMEOUT_SECONDS = 6

_CLIENT = None


class Client(requests.Session):
    def __init__(self, base_url=None, timeout=DEFAULT_TIMEOUT_SECONDS, cert=None, ca_cert=None):
        super(Client, self).__init__()
        self.base_url = base_url

        if cert:
            self.cert = cert
        if ca_cert:
            self.verify = ca_cert
        else:
            self.verify = False

        if self.base_url.endswith("/"):
            self.base_url = base_url[:-1]
        self._timeout = timeout

    def _set_request_timeout(self, kwargs):
        kwargs.setdefault("timeout", self._timeout)
        return kwargs

    def _raise_for_status(self, response):
        """
        Raises stored :class:`APIError`, if one occurred.
        :param response:
        :param explanation:
        :return: None
        """
        try:
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            raise APIError(e, response)

    def _url(self, path):
        return "{0}{1}".format(self.base_url, path)

    def _post(self, url, **kwargs):
        return self.post(url, **self._set_request_timeout(kwargs))

    def _post_json(self, url, data, **kwargs):
        if "headers" not in kwargs:
            kwargs["headers"] = {}
        kwargs["headers"]["Content-Type"] = "application/json"
        return self._post(url, data=json.dumps(data), **kwargs)

    def _put(self, url, **kwargs):
        return self.put(url, **self._set_request_timeout(kwargs))

    def _patch(self, url, **kwargs):
        return self.patch(url, **self._set_request_timeout(kwargs))

    def _patch_json(self, url, data, **kwargs):
        if "headers" not in kwargs:
            kwargs["headers"] = {}
        kwargs["headers"]["Content-Type"] = "application/json"
        return self._patch(url, data=json.dumps(data), **kwargs)

    def _get(self, url, **kwargs):
        for i in range(0, 3):
            try:
                return self.get(url, **self._set_request_timeout(kwargs))
            except:
                LOG.info("base_client_request_retry:{}".format(url))
        raise InternalServerError(gettext("pull image from registry error"))

    def _head(self, url, **kwargs):
        return self.head(url, **self._set_request_timeout(kwargs))

    def _delete(self, url, **kwargs):
        return self.delete(url, **self._set_request_timeout(kwargs))

    def _result(self, response, is_json=True, is_binary=False):
        # assert not (is_json and is_binary)
        self._raise_for_status(response)
        if is_json:
            return response.json()
        if is_binary:
            return response.content
        return response.text


class APIError(requests.exceptions.HTTPError):
    def __init__(self, message, response, *args, **kwargs):
        # requests 1.2 supports response as a keyword argument, but
        # requests 1.1 doesn't
        super(APIError, self).__init__(message, *args, **kwargs)
        self.response = response

        self.error_id = None
        self.explanation = None

        if response and response.content:
            try:
                self.error_id = response.json().get("id")
                self.explanation = response.json().get("message")
            except:
                pass

    def __str__(self):
        message = super(APIError, self).__str__()

        if self.is_response_none():
            # LOG.error("Registry url Error")
            message = gettext("Registry url Error")

        elif self.is_client_error():
            # LOG.error("{} Client Error: {}".format(self.response.status_code, self.response.reason))
            message = gettext("{} Client Error: {}").format(self.response.status_code, self.response.reason)

        elif self.is_server_error():
            # LOG.error("{} Server Error: {}".format(self.response.status_code, self.response.reason))
            message = gettext("{} Server Error: {}").format(self.response.status_code, self.response.reason)

        if self.explanation:
            LOG.error(f'{message} ("{self.explanation}")')
            message = gettext('{} ("{}")').foramt(message, self.explanation)
        return message.__str__()

    def is_response_none(self):
        return self.response == None

    def is_not_found(self):
        return self.response.status_code == 404

    def is_auth_error(self):
        return self.response.status_code == 401

    def is_client_error(self):
        return 400 <= self.response.status_code < 500

    def is_server_error(self):
        return 500 <= self.response.status_code < 600
