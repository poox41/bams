#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/9/7 下午3:51
"""

from marshmallow import Schema, fields

from app.schema import BasicAuthHeader

"""
deprecated ,it not work any more, please use app.utile.APIException
"""
# noinspection PyUnresolvedReferences
from app.utils.api_exception import (
    BadRequestException as BadRequest,
    UnAuthenticatedException as UnAuthenticated,
    NotFoundException as NotFound,
    ConflictException as Conflict,
)


class Blob(Schema):
    id = fields.String(required=True)


class UploadFileWithBasicAuth(BasicAuthHeader):
    content_type = fields.Constant("multipart/form-data", dump_to="Content-Type")


class ResourceSchema(Schema):
    key = fields.String()
    fsize = fields.Integer()
    id = fields.String()
    filename = fields.String()
    file_type = fields.String()
    suffix = fields.String()
    file_size = fields.String()
    storage_type = fields.String()
    file_status = fields.String()
    file_path = fields.String()
    url = fields.String()
    created_at = fields.Integer()


class UploadFileSchema(Schema):
    filename = fields.String()
    file_type = fields.String()
    suffix = fields.String()
    file_size = fields.Integer()
    storage_type = fields.String()
    file_path = fields.String()
    file_status = fields.String()
