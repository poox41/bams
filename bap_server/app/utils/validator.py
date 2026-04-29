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

import json
import logging
import time

from flask import Response, request, g
from flask_babel import lazy_gettext as gettext
from marshmallow import Schema

from app.audit_log.service import save_audit_log, init_audit_log
from app.auth.auth import check_permission
from app.schema import BearerAuthHeader
from app.config.common import config
from app.utils.api_exception import (
    BadRequestException,
    ConflictException,
    InternalServerError,
    NotFoundException,
    UnAuthenticatedException,
)
from app.utils.common import PaginationHandler
from app.utils.flaskparser import parser
from app.settings.settings import get_setting_by_type_and_key, create_or_update_setting

LOG = logging.getLogger(__name__)
COMMON_RESPONSE_CODE = {
    "400": BadRequestException,
    "401": UnAuthenticatedException,
    "404": NotFoundException,
    "409": ConflictException,
}

COMMON_MAP = {
    "AUDIT_LOG.OPEN_STATUS": {"value": "CLOSE", "expired_at": int(time.time()) + 300},
    "PERMISSION.OPEN_STATUS": {"value": "CLOSE", "expired_at": int(time.time()) + 300},
}


def init_common_map():
    global COMMON_MAP
    log_status = get_setting_by_type_and_key("AUDIT_LOG", "OPEN_STATUS")
    if not log_status:
        create_or_update_setting("AUDIT_LOG", "OPEN_STATUS", "OPEN")
        COMMON_MAP["AUDIT_LOG.OPEN_STATUS"]["value"] = "OPEN"
    else:
        COMMON_MAP["AUDIT_LOG.OPEN_STATUS"] = {"value": log_status.config_value, "expired_at": int(time.time()) + 300}
    permission_status = get_setting_by_type_and_key("PERMISSION", "OPEN_STATUS")
    if not permission_status:
        create_or_update_setting("PERMISSION", "OPEN_STATUS", "OPEN")
        COMMON_MAP["PERMISSION.OPEN_STATUS"]["value"] = "OPEN"
    else:
        COMMON_MAP["PERMISSION.OPEN_STATUS"] = {
            "value": permission_status.config_value,
            "expired_at": int(time.time()) + 300,
        }


def get_map_value(config_type, key):
    global COMMON_MAP
    map_key = config_type + "." + key
    open_status = COMMON_MAP[config_type + "." + key]
    value = open_status["value"]
    expired_at = open_status["expired_at"]
    if expired_at < int(time.time()):
        log_open_status = get_setting_by_type_and_key(config_type, key)
        value = log_open_status.config_value if log_open_status else None
        COMMON_MAP[map_key] = {
            "value": value,
            "expired_at": int(time.time()) + 300,
        }
    return value


class ViewFuncWarpper(object):
    """
    API Gataway 负责路由，参数检查，格式转化
    参数
    """

    default_header = BearerAuthHeader

    def __init__(
        self,
        view_func,
        responses=None,
        description="",
        header=BearerAuthHeader,
        header_opts=None,
        path=None,
        path_opts=None,
        query=None,
        query_opts=None,
        body=None,
        body_opts=None,
        files=None,
        tags=None,
        check_perm=None,
        audit_log=None,
    ):
        """

        :param view_func: 具体的service 层方法，需要返回 mode,status_code (mode可以是json，schema解析后的json，数据库model)或抛出 APIException(使用APIException的子类)
        :param responses:
        :param description: 接口描述信息，用于生成api文档
        :param header: header 的schema .用于校验header 数据格式，如 BearerAuthHeader,BasicAuthHeader
        :param header_opts:  header schema 的 opts .用于校验header 数据格式
        :param path: path 的schema .用于校验path 数据格式
        :param path_opts: path schema 的 opts .用于校验path 数据格式
        :param query: query 的schema .用于校验query (request.args) 数据格式
        :param query_opts: query schema 的 opts .用于校验query  (request.args)  数据格式
        :param body: body 的schema .用于校验query (request.args) 数据格式
        :param body_opts: body schema 的 opts .用于校验body (request.get_json())  数据格式
        :param files:
        :param tags: 接口的tags，用于生成api文档
        :param check_perm: 接口的check_perm，用于接口鉴权，使用方式为 check_perm={router_name='', access_code='}
        """
        self.view_func = view_func
        self.__name__ = view_func.__name__
        self.description = description
        self.header, self.header_opts = header, {} if header_opts is None else header_opts
        self.path, self.path_opts = path, {} if path_opts is None else path_opts
        self.query, self.query_opts = query, {} if query_opts is None else query_opts
        self.body, self.body_opts = body, {} if body_opts is None else body_opts
        self.header_schema = self.header(**self.header_opts) if self.header is not None else None
        self.path_schema = self.path(**self.path_opts) if self.path is not None else None
        self.body_schema = self.body(**self.body_opts) if self.body is not None else None
        self.query_schema = self.query(**self.query_opts) if self.query is not None else None
        self.tags = tags if tags is not None else []
        self.check_perm = check_perm if check_perm is not None else None
        self.audit_log = audit_log if audit_log is not None else None

        if responses:
            self.responses = {}
            for code, schema in responses.items():
                self.responses.__setitem__(code, {"description": schema.get("description")})
                if int(code) < 400 and schema.get("schema", None) is not None:
                    if schema.get("schema").__name__ == "PaginateSchema":
                        set_data = schema.get("schema")()
                        for k, v in schema.get("opts", {}).items():
                            setattr(set_data.fields["data"], k, v)
                    else:
                        set_data = schema.get("schema")(**(schema.get("opts", {})))
                    self.responses[code].__setitem__("schema", set_data)
        else:
            self.responses = None

        self.files = files

    def dump_data(self, obj, code):
        response = self.responses.get(str(code), None)
        # if dict or dict of list  ,not dump again
        if (
            response
            and response.get("schema")
            and not isinstance(obj, dict)
            and not (isinstance(obj, list) and obj and isinstance(obj[0], dict))
        ):
            obj = response.get("schema").dump(obj).data
        else:
            response_schema = COMMON_RESPONSE_CODE.get(str(code), None)
            if response_schema:
                if obj.get("error_info"):
                    raise response_schema(obj.get("error_info"))
                raise InternalServerError(obj)
        try:
            if self.is_new_api():
                data = {"data": obj}
                if config.RETURN_SQL and hasattr(g, "sql_log"):
                    data["sql"] = g.sql_log
            else:
                data = obj

            body = json.dumps(data)
        except Exception as e:
            LOG.exception("api view respose resolve error %s" % str(e))
            raise InternalServerError(gettext("can not dump {obj}").format(obj=obj))
        return Response(response=body, status=code, mimetype="application/json")

    def __call__(self, **kwargs):
        errors = {}
        if self.audit_log and get_map_value("AUDIT_LOG", "OPEN_STATUS") == "OPEN":
            init_audit_log(detail=self.description)
        if self.check_perm and get_map_value("PERMISSION", "OPEN_STATUS") == "OPEN":
            check_permission(self.check_perm.get("router_name"), self.check_perm.get("access_code"))
        if self.header:
            _, _errors = self.header_schema.load(request.headers)
            if _errors:
                raise BadRequestException(gettext("need authentication"))
            errors.update(_errors)
        if self.path:
            _, _errors = self.path_schema.load(kwargs)
            errors.update(_errors)
        if self.query:
            try:
                parser.parse(self.query_schema, request, ("querystring",))
            except Exception as e:
                raise BadRequestException(e)
        if self.body:
            if not request.is_json:
                raise BadRequestException(gettext("request data is not a json"))
            _, _errors = self.body_schema.load(request.get_json())
            errors.update(_errors)
        if errors.__len__() > 0:
            raise BadRequestException(errors)
        ret = self.view_func(**kwargs)

        if isinstance(ret, Response):
            pass
        elif isinstance(ret, tuple):
            obj, code = ret
            ret = self.dump_data(obj, code)
        elif self.view_func.__name__.startswith("delete_"):
            ret = Response(response=json.dumps({"data": {}}), status=204, mimetype="application/json")
        elif isinstance(ret, PaginationHandler):
            try:
                body = json.dumps(ret(self.responses.get(str(200), {}).get("schema")))
                ret = Response(response=body, status=200, mimetype="application/json")
            except Exception as e:
                LOG.exception(f"api view respose resolve error {str(e)}")
                raise InternalServerError(gettext("can not dump paginate data"))
        else:
            obj = ret
            code = 201 if self.view_func.__name__.startswith("create_") else 200
            ret = self.dump_data(obj, code)
        # 判断是否需要打印sql
        # if config.RETURN_SQL and hasattr(g, "sql_log"):
        #     print(json.dumps(g.sql_log, sort_keys=True, indent=4, separators=(",", ":")))
        audit_log = getattr(g, "audit_log", None)
        if audit_log:
            save_audit_log(audit_log)
        return ret

    def is_new_api(self):
        """判断是否新api"""
        urls = [
            "/user",
            "/settings",
            "/projects",
            "/serving",
            "/login",
            "/monitor",
            "/metrics",
            "/enhancement",
            "/organizations",
            "/file_manager",
        ]
        for i in urls:
            if i in request.path:
                return False
        else:
            return True
