# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/16 上午11:25
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import requests
from urllib import parse
from app.config.common import config


class RestClient(object):
    """
    通用 Restful API客户端
    """

    timeout = 2

    def __init__(self, base_url="", timeout=2, headers=None):
        '''
        Constructor
        '''
        self.base_url = base_url
        (scheme, netloc, _path, _query, _fragment) = parse.urlsplit(base_url)
        self.scheme = scheme
        if netloc.find(':') > 0:
            (host, port) = netloc.split(':')
            self.host = host
            self.port = int(port)
        else:
            self.host = netloc
            self.port = None

        self.timeout = timeout

        self.headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "*/*"
        }
        if headers:
            assert isinstance(headers, dict)
            self.headers.update(headers)

    def request_get(self, path, get_args={}, headers={}):
        return self.request(path, 'GET', get_args=get_args, headers=headers)

    def request_delete(self, path, get_args={}, headers={}):
        return self.request(path, 'DELETE', get_args=get_args, headers=headers)

    def request_head(self, path, get_args={}, headers={}):
        return self.request(path, 'HEAD', get_args=get_args, headers=headers)

    def request_post(self, path, get_args={}, post_args={}, headers={}, body=''):
        return self.request(path, 'POST', get_args=get_args, post_args=post_args, headers=headers, body=body)

    def request_put(self, path, get_args={}, post_args={}, headers={}, body=''):
        return self.request(path, 'PUT', get_args=get_args, post_args=post_args, headers=headers, body=body)

    def request(self, path, method='GET', get_args={}, post_args={}, files={}, headers={}, body=''):
        if not headers:
            headers = self.headers
        if not 'Content-Type' in headers:
            headers['Content-Type'] = 'application/x-www-form-urlencoded'

        if self.port:
            url = '%s://%s:%s%s' % (self.scheme, self.host, self.port, path)
        else:
            url = '%s://%s%s' % (self.scheme, self.host, path)
        headers['User-Agent'] = 'Rest Client'

        if get_args:
            url += '?' + parse.urlencode(get_args, encoding='utf-8')
        if post_args:
            body = parse.urlencode(post_args)
        headers['Content-Length'] = str(len(body)) if body else str(0)

        if method.lower() == 'get':
            resp = requests.get(url, params=get_args, headers=headers, timeout=self.timeout)
        elif method.lower() == 'post':
            resp = requests.post(url, data=body, headers=headers, timeout=self.timeout)
        elif method.lower() == 'put':
            resp = requests.put(url, data=body, headers=headers, timeout=self.timeout)
        elif method.lower() == 'delete':
            resp = requests.delete(url, params=post_args, headers=headers, timeout=self.timeout)
        else:
            resp = requests.get(url, headers=headers, timeout=self.timeout)
        if config.DEBUG_MODEL:
            print(resp.status_code)
            print(resp.text)
        return resp.status_code, resp.text