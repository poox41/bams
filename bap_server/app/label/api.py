# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: api.py
@Software: PyCharm
@Time    : 2021/12/28 10:30 上午
"""
from flask import Blueprint

from app.label.schema import TagGroupSchema, TagLabelSchema
from app.label.view import (
    create_label_view,
    list_label_view,
    delete_label_view,
    create_tag_view,
    list_tag_view,
    update_tag_view,
    delete_tag_view,
)
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

label_management = Blueprint("label_management", __name__)

label_management.add_url_rule(
    rule="/v1/spaces/<space_id>/taggroup",
    view_func=ViewFuncWarpper(
        create_label_view,
        description="创建标签组",
        body=TagGroupSchema,
        body_opts={"only": ("label_group_name", "description")},
        responses={
            "200": {"description": "创建标签组成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["label",],
        audit_log=True,
        check_perm={"router_name": "TagList", "access_code": "label.manage"},
    ),
    methods=["POST"],
)

label_management.add_url_rule(
    rule="/v1/spaces/<space_id>/taggroup",
    view_func=ViewFuncWarpper(
        list_label_view,
        description="列出标签组列表",
        query=TagGroupSchema,
        query_opts={"only": ("label_group_name")},
        responses={
            "200": {"schema": paginate_schema(TagGroupSchema), "opts": {"many": True}, "description": u"标签信息"},
            "404": {"schema": APIException, "description": u"找不到对应的标签组列表"},
        },
        tags=["label",],
        check_perm={"router_name": "TagList", "access_code": "label.query"},
    ),
    methods=["GET"],
)

label_management.add_url_rule(
    rule="/v1/spaces/<space_id>/taggroup/<tag_group_id>",
    view_func=ViewFuncWarpper(
        delete_label_view,
        description=u"删除标签组",
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "标签组不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["label",],
        audit_log=True,
        check_perm={"router_name": "TagList", "access_code": "label.manage"},
    ),
    methods=["DELETE"],
)

label_management.add_url_rule(
    rule="/v1/spaces/<space_id>/taglabel",
    view_func=ViewFuncWarpper(
        create_tag_view,
        description="创建标签",
        body=TagLabelSchema,
        body_opts={"only": ("tag_group_id", "label_name")},
        responses={
            "200": {"description": "创建标签成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["tag",],
        audit_log=True,
        check_perm={"router_name": "TagList", "access_code": "label.manage"},
    ),
    methods=["POST"],
)

label_management.add_url_rule(
    rule="/v1/spaces/<space_id>/taglabel/<tag_group_id>",
    view_func=ViewFuncWarpper(
        list_tag_view,
        description="标签列表",
        query=TagLabelSchema,
        query_opts={"only": ("label_name")},
        responses={
            "200": {"schema": paginate_schema(TagLabelSchema)},
            "404": {"schema": APIException, "description": u"找不到对应的标签列表"},
        },
        tags=["tag",],
        check_perm={"router_name": "TagList", "access_code": "label.query"},
    ),
    methods=["GET"],
)

label_management.add_url_rule(
    rule="/v1/spaces/<space_id>/taglabel/<tag_label_id>",
    view_func=ViewFuncWarpper(
        update_tag_view,
        description="编辑标签",
        body=TagLabelSchema,
        body_opts={"only": ("tag_group_id", "label_name")},
        responses={
            "200": {"schema": TagLabelSchema, "description": u"修改成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["tag",],
        audit_log=True,
        check_perm={"router_name": "TagList", "access_code": "label.manage"},
    ),
    methods=["PATCH"],
)

label_management.add_url_rule(
    rule="/v1/spaces/<space_id>/taglabel/<tag_label_id>",
    view_func=ViewFuncWarpper(
        delete_tag_view,
        description="删除标签",
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "标签不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["tag",],
        audit_log=True,
        check_perm={"router_name": "TagList", "access_code": "label.manage"},
    ),
    methods=["DELETE"],
)
