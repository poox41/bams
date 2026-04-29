#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/4/19 下午3:50
"""
import logging

from flask_babel import lazy_gettext as gettext
from werkzeug.exceptions import BadRequest

from app.space.models import Space
from app.space.schema import SpaceSchema
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper

LOG = logging.getLogger(__name__)


def create_demo_view():
    with sqlalchemy_session() as session:
        return session.query(Space).first()


def list_demo_view():
    with sqlalchemy_session() as session:
        return session.query(Space).all()


def update_demo_view(demo_id):
    with sqlalchemy_session() as session:
        LOG.info(f"update demo {demo_id} ok (no need to return)")
        return session.query(Space).first()


def get_demo_view(demo_id):
    with sqlalchemy_session() as session:
        LOG.info(f"get demo {demo_id} ok (no need to return)")
        return session.query(Space).first()


def delete_demo_view(demo_id):
    LOG.info(f"delete demo {demo_id} ok (no need to return)")


def setUp_demo_api(app):
    app.add_url_rule(
        rule="/v1/test_demo",
        view_func=ViewFuncWarpper(
            create_demo_view,
            description="创建demo",
            responses={
                "201": {"schema": SpaceSchema},
            },
        ),
        methods=["POST"],
    )
    app.add_url_rule(
        rule="/v1/test_demo",
        view_func=ViewFuncWarpper(
            list_demo_view,
            description="查询demo",
            responses={
                "200": {"schema": SpaceSchema, "opts": {"many": True}},
            },
        ),
        methods=["GET"],
    )
    app.add_url_rule(
        rule="/v1/test_demo/<demo_id>",
        view_func=ViewFuncWarpper(
            get_demo_view,
            description="查询单个demo",
            responses={
                "200": {"schema": SpaceSchema},
            },
        ),
        methods=["GET"],
    )
    app.add_url_rule(
        rule="/v1/test_demo/<demo_id>",
        view_func=ViewFuncWarpper(
            update_demo_view,
            description="更新单个demo",
            responses={
                "200": {"schema": SpaceSchema},
            },
        ),

        methods=["PATCH", "PUT"],
    )
    app.add_url_rule(
        rule="/v1/test_demo/<demo_id>",
        view_func=ViewFuncWarpper(
            delete_demo_view,
            description="删除单个demo"
        ),

        methods=["DELETE"],
    )


def exception_1():
    raise Exception(gettext("test exception"))


def exception_2():
    raise BadRequest("test BadRequest")


def exception_3():
    raise APIException(404, "test api exception")


def setUpExceptionApiView(app):
    app.add_url_rule(
        rule="/v1/test_exception/1",
        view_func=ViewFuncWarpper(
            exception_1,
        ),
        methods=["GET"],
    )
    app.add_url_rule(
        rule="/v1/test_exception/2",
        view_func=ViewFuncWarpper(
            exception_2,
        ),
        methods=["GET"],
    )
    app.add_url_rule(
        rule="/v1/test_exception/3",
        view_func=ViewFuncWarpper(
            exception_3,
        ),
        methods=["GET"],
    )
