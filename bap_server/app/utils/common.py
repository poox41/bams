import json
import logging
import os
import threading
import zipfile
from flask import request, g
from flask_babel import gettext
from marshmallow.schema import Schema, fields
import math
from sqlalchemy.orm import Query, query
from flask import has_app_context, _app_ctx_stack
from app.utils import file_storage
from app.config.common import config
import random
import string
from app.utils.api_exception import BadRequestException

from collections import namedtuple

LOG = logging.getLogger(__name__)


class FlaskThread(threading.Thread):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not has_app_context():
            raise RuntimeError("不在上下文中")
        self.app_ctx = _app_ctx_stack.top
        self.user = g.user
        self.space = g.space

    def run(self):
        try:
            self.app_ctx.push()
            # 填充g对象
            from flask import g

            g.user = self.user
            g.space = self.space

            super().run()
        finally:
            self.app_ctx.pop()


def paginate_schema(sc: Schema) -> Schema:
    return type(
        "PaginateSchema",
        (Schema,),
        dict(
            total_count=fields.Integer(),
            current_page=fields.Integer(),
            total_page=fields.Integer(),
            data=fields.Nested(sc, many=True),
        ),
    )


def customize_paginate_schema(sc: Schema) -> Schema:
    return type(
        "CustomizePaginateSchema",
        (Schema,),
        dict(
            total_count=fields.Integer(),
            current_page=fields.Integer(),
            total_page=fields.Integer(),
            version_total_count=fields.Integer(),
            data=fields.Nested(sc, many=True),
        ),
    )


class PaginationHandler(object):
    """
    分页处理
    explame:
        分页序列化
        response = {
            "200": {"schema": paginate_schema(xxxSchema), "opts": {"exclude": ["id", "created_at"]}
        }
        # 声明query或列表数据
        q = session.query(xx).filter()
        # 执行query
        p = PaginationHandler(q)
        # orm查询结果
        p.data
        # 直接返回p
        return p
    """

    def __init__(self, query=None):
        self.args = request.args.copy()
        self.page = int(self.args.get("page", 1, type=int))
        self.limit = int(self.args.get("limit", 20, type=int))
        self.data, self.total = None, 0
        if self.page > 0:
            self.offset = (self.page - 1) * self.limit
        elif self.page == -1:
            self.offset = self.limit
        else:
            raise BadRequestException(gettext("Invalid query parameter."))
        if query is not None:
            self.data, self.total = self.get_query_data(query)

    def get_query_data(self, query):
        """
        获取query返回数据和total
        @param query: 数据库query对象
        @return: tuple, example: (query_data, total)
        """
        if isinstance(query, Query):
            data = query.paginate(self.limit, self.offset).all()
            total = query.count()
        else:
            total = len(query)
            data = query[self.offset : self.offset + self.limit]
        return data, total

    def inject_paginate_data(self, data, total):
        """
        插入分页数据
        """
        if not isinstance(data, list):
            raise ValueError("inject paginate data must be type list")
        if data is None:
            data = []

        self.data = data
        self.total = total

    def paginate(self, query):
        """
        生成paginate数据
        @param query: 数据库query对象
        """
        self.data = query.paginate(self.limit, self.offset).all()
        self.total = query.count()

    def __call__(self, sc):
        if self.data is None:
            raise ValueError("must call inject_paginate_data or paginate first")
        data = {
            "total_count": self.total,
            "current_page": self.page,
            "total_page": math.ceil(self.total / self.limit) or 1,
            "data": self.data,
        }
        if sc:
            sc = sc.fields["data"].schema
            data["data"] = sc.dump(self.data).data
        if config.RETURN_SQL and hasattr(g, "sql_log"):
            data["sql"] = g.sql_log
        return data


class CustomizePaginationHandler(PaginationHandler):
    def __call__(self, sc):
        if self.data is None:
            raise ValueError("must call inject_paginate_data or paginate first")
        data = {
            "total_count": self.total,
            "current_page": self.page,
            "total_page": math.ceil(self.total / self.limit) or 1,
            "data": self.data,
            "version_total_count": self.version_total_count,
        }
        if sc:
            sc = sc.fields["data"].schema
            data["data"] = sc.dump(self.data).data
        if config.RETURN_SQL and hasattr(g, "sql_log"):
            data["sql"] = g.sql_log
        return data


def zip_dir(dir_path, output_file_path, exclude_file=[], exclude_dir=None):
    """
    压缩指定文件夹

    :param dirpath: 目标文件夹路径
    :param outFullName: 压缩文件保存路径+xxxx.zip
    :return: 无
    """
    new_dir_path = file_storage.path_hijack(dir_path)
    zip = zipfile.ZipFile(file_storage.path_hijack(output_file_path), "w", zipfile.ZIP_DEFLATED)
    for path, dirnames, filenames in os.walk(new_dir_path):
        # 去掉目标跟路径，只对目标文件夹下边的文件及文件夹进行压缩
        file_path = path.replace(new_dir_path, "")
        if exclude_dir and f"/{exclude_dir}" in file_path:
            continue
        for filename in filenames:
            if filename in exclude_file:
                continue
            zip.write(os.path.join(path, filename), os.path.join(file_path, filename))
    zip.close()


def zip_file(file_path, output_file_path):
    """
    压缩指定文件

    :param file_path: 目标文件路径
    :param outFullName: 压缩文件保存路径+xxxx.zip
    :param filename : 文件名
    :return: 无
    """
    filename = file_storage.basename(file_path)
    if not os.path.exists(file_path):
        return
    else:
        zip = zipfile.ZipFile(file_storage.path_hijack(output_file_path), "w", zipfile.ZIP_DEFLATED)
        zip.write(file_path, filename)
        zip.close()


def get_attr(obj, key, default=""):
    if isinstance(obj, dict):
        return obj.get(key, default)
    else:
        return getattr(obj, key, default)


def generate_random_str(randomlength=16):
    """
    生成一个指定长度的随机字符串，其中
    string.digits=0123456789
    string.ascii_letters=abcdefghigklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ
    """
    str_list = [random.choice(string.digits + string.ascii_letters) for i in range(randomlength)]
    random_str = "".join(str_list)
    return random_str
