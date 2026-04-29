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

# -*- coding: utf-8 -*-
"""
@file:      rest_api_agent.py
@author:    lyn
@contact:   tonylu716@gmail.com
@python:    3.5
@editor:    PyCharm
@create:    2017/7/22 23:36 AM
@description:

"""
import requests


class RESTfulApiRequestAgent:
    """
    通用REST API 发包代理类：
        1. 发包统一通过 send_request() 入口
        2. 发包规则通过 request_map 声明
        3. 对CRUD有基本的封装支持
    """
    host = "http://127.0.0.1"
    auth = None
    timeout = 30
    headers = None
    proxies = None
    verify = None
    cert = None

    request_map = {
        "create": {
            "method": requests.post,
            "url": "",
            "form_data_keys": [],
            "param_keys": [],
        },
        "delete": {
            "method": requests.delete,
            "url": "",
            "form_data_keys": [],
            "param_keys": [],
        },
        "list": {
            "method": requests.get,
            "url": "",
            "form_data_keys": [],
            "param_keys": [],
        },
        "retrieve": {
            "method": requests.get,
            "url": "",
            "form_data_keys": [],
            "param_keys": [],
        },
        "update": {
            "method": requests.put,
            "url": "",
            "form_data_keys": [],
            "param_keys": [],
        }
    }

    @staticmethod
    def get_path_keys(url_path):
        """
        取出类似"http://{key}.{key2}.com"中的key列表。

        :param url_path: 普通的url字符串
        :return:
        """
        param_keys = []
        key = {}
        for index in range(len(url_path)):
            if url_path[index] == "{":
                key["l_index"] = index
            if url_path[index] == "}":
                key["r_index"] = index
                param_keys.append(url_path[key["l_index"] + 1: key["r_index"]])
                key = {}
        return param_keys

    def send_request(self, crud_key, kwargs):
        """
            统一发包入口。

        :param crud_key: 增删改查在request_map中对应的键
        :param kwargs: 通用request键值，本方法会按request_map重新分配键指向
            1. 支持timeout, auth, headers
            2. 优先级大于几个类全局同名变量
        :return: 一个普通的response对象
        """
        if crud_key not in self.request_map.keys():
            raise KeyError("Unsupported CRUD_KEY: `{this_key}` "
                           "not in {support_keys}".format(
                this_key=crud_key,
                support_keys=list(self.request_map.keys()))
            )

        # 1. 分配键值, 生成requests.xx()中需要三个参数字典（form／payload／path)
        form_data = {}
        param_data = {}
        request_path_kwargs = {}

        for data_key_name in ["form_data_keys", "param_keys"]:
            self.request_map[crud_key].setdefault(
                data_key_name, self.request_map[crud_key].get(data_key_name, [])
            )

        for k, v in kwargs.items():
            if k in self.request_map[crud_key]["form_data_keys"]:
                form_data[k] = v
            elif k in self.request_map[crud_key]["param_keys"]:
                param_data[k] = v
            elif k in self.get_path_keys(url_path=self.request_map[crud_key]["url"]):
                request_path_kwargs[k] = v

        # 2. 过滤无效键值
        request = self.request_map[crud_key]
        handled_form_data = {}
        handled_param_data = {}

        def insert_params_to_data(data_keys_name, data,
                                  handled_data, check_seriously=False):
            """
                1. 检查param, form_data的所有传入key是否可用, 抛出异常key
                2. 全部可用，则利用公共子集生成新的字典
            """
            if check_seriously:
                for key in data.keys():
                    if key not in request[data_keys_name]:
                        raise KeyError("'{}' not in data available keys: {}".format(
                            key, request[data_keys_name]
                        ))
            for key in set(data.keys()) & set(request[data_keys_name]):
                handled_data[key] = data[key]

        insert_params_to_data("form_data_keys", form_data, handled_form_data)
        insert_params_to_data("param_keys", param_data, handled_param_data)

        return request["method"](
            url=self.host + request["url"].format(**request_path_kwargs),
            data=handled_form_data,
            json=kwargs.get("json", None),
            params=handled_param_data,
            auth=self.auth if not kwargs.get("auth", None) else kwargs["auth"],
            timeout=self.timeout if not kwargs.get("timeout", None) else kwargs["timeout"],
            headers=self.headers if not kwargs.get("headers", None) else kwargs["headers"],
            proxies=self.proxies if not kwargs.get("proxies", None) else kwargs["proxies"],
            verify=self.verify if not kwargs.get("verify", None) else kwargs["verify"],
            cert=self.cert if not kwargs.get("cert", None) else kwargs["cert"]
        )

    def unit_test(self, kwargs):
        """
            由于结构相似，可写作形式化测试。
        :param kwargs:
        :return:
        """
        test_res = []
        for rq_key in self.request_map.keys():
            if rq_key == "delete":
                continue
            unit_res = {
                "method": rq_key,
                "result": getattr(self, rq_key)(**kwargs)
            }
            test_res.append(unit_res)
        return test_res

    def retrieve(self, *args, **kwargs):
        # 对象详情读取
        return self.send_request("retrieve", kwargs).json()

    def list(self, *args, **kwargs):
        # 对象列表读取
        return self.send_request("list", kwargs).json()

    def create(self, *args, **kwargs):
        # 对象创建
        return self.send_request("create", kwargs).json()

    def update(self, *args, **kwargs):
        # 对象更新
        return self.send_request("update", kwargs).json()

    def delete(self, *args, **kwargs):
        # 对象删除
        return self.send_request("delete", kwargs).json()
