#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/2/8 13:38
"""
from flask_babel import lazy_gettext as gettext

from app.auth.auth import require_login
from app.quota_specification.models import QuotaSpecification
from app.quota_specification.schema import QuotaSpecSchema
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import BadRequestException, ConflictException
from app.utils.common import PaginationHandler


def check_parm(spec_schema):
    """参数校验"""
    if ("name" or "cpu" or "gpu" or "memory" or "desc") not in spec_schema:
        raise BadRequestException(gettext("name, cpu, gpu, memory, desc can't be None"))
    if len(spec_schema["name"]) > 45:
        raise BadRequestException(gettext("name length can't be longer than 45"))
    if spec_schema["cpu"] <= 0:
        raise BadRequestException(gettext("cpu can't be zero or less than zero"))
    if spec_schema["memory"] <= 0:
        raise BadRequestException(gettext("memory can't be zero or less than zero"))


def add_quota_spec(spec_schema):
    """新增配额规格"""
    require_login()
    with sqlalchemy_session() as session:
        # 参数校验
        check_parm(spec_schema)
        name = spec_schema["name"]
        quota_spec = session.query(QuotaSpecification).filter(QuotaSpecification.name == name).first()
        if quota_spec:
            raise ConflictException(gettext("quota exist {}").format(name))

        quota_spec = QuotaSpecification(
            name=name,
            cpu=spec_schema["cpu"],
            gpu=spec_schema["gpu"],
            memory=spec_schema["memory"],
            desc=spec_schema["desc"],
        )
        session.add(quota_spec)
        session.flush()
        return QuotaSpecSchema().dump(quota_spec).data


def update_quota_spec(spec_schema):
    """修改配额规格"""
    require_login()
    with sqlalchemy_session() as session:
        if "id" not in spec_schema:
            raise BadRequestException(gettext("id can't be None"))
        spec_id = spec_schema["id"]
        # 参数校验
        check_parm(spec_schema)
        quota_spec = session.query(QuotaSpecification).filter(QuotaSpecification.id == spec_id).first()
        if not quota_spec:
            raise BadRequestException(gettext("quota_spec id {} not exist").format(spec_id))
        if quota_spec.name == "最小配置" or quota_spec.name == "训练配置":
            raise BadRequestException(gettext("can't update default spec"))
        quota_spec.name = spec_schema["name"]
        quota_spec1 = session.query(QuotaSpecification).filter(QuotaSpecification.name == quota_spec.name).first()
        if quota_spec1 and quota_spec1.id != spec_id:
            raise ConflictException(gettext("quota_spec name {} exist").format(quota_spec.name))
        quota_spec.cpu = spec_schema["cpu"]
        quota_spec.gpu = spec_schema["gpu"]
        quota_spec.memory = spec_schema["memory"]
        quota_spec.desc = spec_schema["desc"]
        session.add(quota_spec)
        session.flush()
        return QuotaSpecSchema().dump(quota_spec).data


def delete_quota_spec(spec_id):
    """删除"""
    with sqlalchemy_session() as session:
        quota_spec = session.query(QuotaSpecification).filter(QuotaSpecification.id == spec_id).first()
        if not quota_spec:
            raise BadRequestException(gettext("spec {} not exist").format(spec_id))
        if quota_spec.name == "最小配置" or quota_spec.name == "训练配置":
            raise BadRequestException(gettext("can't delete default spec"))
        quota_spec.delete()
        session.flush()


def list_quota_spec(name, paginated=True):
    """"""
    with sqlalchemy_session() as session:
        specs = get_all_qupta_spec(name, session)
        if paginated:
            data = PaginationHandler(specs)
        else:
            data = specs.all()
        return data


def get_quota_spec(spec_id):
    """"""
    with sqlalchemy_session() as session:
        spec = session.query(QuotaSpecification).filter(QuotaSpecification.id == spec_id).first()
        if not spec:
            raise BadRequestException(gettext("spec {} not exist").format(spec_id))
        return spec


def list_all_quota_spec(name):
    """"""
    with sqlalchemy_session() as session:
        specs = get_all_qupta_spec(name, session)
        return specs


def get_all_qupta_spec(name, session):
    if name:
        specs = (
            session.query(QuotaSpecification)
            .filter(QuotaSpecification.name.ilike("%{}%".format(name.replace("%", "\%"))))
            .order_by(QuotaSpecification.created_at.desc())
            .all()
        )
    else:
        specs = session.query(QuotaSpecification).order_by(QuotaSpecification.created_at.desc()).all()
    return specs
