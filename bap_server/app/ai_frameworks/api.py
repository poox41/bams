# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: api.py
@Software: PyCharm
@Time    : 2022/2/11 10:01 上午
"""
from flask import Blueprint

from app.ai_frameworks.schema import AiFrameWorkSchema
from app.ai_frameworks.view import list_ai_frameworks_view
from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper

ai_framework_management = Blueprint("ai_framework_management", __name__)

ai_framework_management.add_url_rule(
    rule="/v1/ai_framework",
    view_func=ViewFuncWarpper(
        list_ai_frameworks_view,
        description=u"列出AI框架信息",
        responses={
            "200": {"schema": AiFrameWorkSchema, "description": u"框架信息"},
            "404": {"schema": APIException, "description": u"找不到对应的框架信息"},
        },
        tags=["ai_framework"],
    ),
    methods=["GET"],
)
