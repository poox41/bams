# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: view.py
@Software: PyCharm
@Time    : 2021/12/28 11:04 上午
"""
from flask import request
from flask_babel import lazy_gettext as gettext
import logging
from app.auth.auth import get_current_user
from app.label.models import TagGroupModel, TagLabelModel
from app.label.schema import TagGroupSchema, TagLabelSchema
from app.label.service import (
    check_label_exists_by_name,
    list_label_group,
    check_tag_exists_by_name,
    check_tag_exists_by_group,
    list_tag_service,
    count_label_in_group,
)
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import ConflictException, NotFoundException

LOG = logging.getLogger(__name__)


def create_label_view(space_id):
    """
    创建标签组
    Args:
        space_id:

    Returns:

    """
    current_user = get_current_user()
    user_name = current_user.name
    user_id = current_user.id
    label_date, _ = TagGroupSchema(exclude=("id")).load(request.get_json())
    with sqlalchemy_session() as session:
        label_group_name = label_date.get("label_group_name")
        if not label_group_name:
            raise ConflictException(gettext("label_group_name {} can not be null").format(label_group_name))
        if check_label_exists_by_name(space_id, label_group_name):
            raise ConflictException(gettext("label_group_name {} is exists").format(label_group_name))

        label = TagGroupModel(
            description=label_date.get("description", ""),
            label_group_name=label_date["label_group_name"],
            space_id=space_id,
            user_name=user_name,
            user_id=user_id,
        )
        session.add(label)
        session.flush()
        LOG.info("{} label created ! ".format(label.label_group_name))
        return TagGroupSchema().dump(label).data, 200


def list_label_view(space_id):
    """标签组列表"""
    return list_label_group(space_id)


def delete_label_view(space_id, tag_group_id):
    """删除标签组"""
    with sqlalchemy_session() as session:
        tag_group = (
            session.query(TagGroupModel)
            .filter(TagGroupModel.id == tag_group_id, TagGroupModel.space_id == space_id)
            .first()
        )
        if not tag_group:
            LOG.info(" tag_group {} not exists").format(tag_group)

        tag_group.delete()
        session.add(tag_group)

    with sqlalchemy_session() as session:
        tags = (
            session.query(TagLabelModel)
            .filter(TagLabelModel.tag_group_id == tag_group_id, TagLabelModel.space_id == space_id)
            .all()
        )

        if tags:
            for tag in tags:
                tag.delete()
                session.add(tag)

        return {}, 200


def create_tag_view(space_id):
    """创建标签"""
    tag_data, _ = TagLabelSchema(exclude=("id")).load(request.get_json())
    with sqlalchemy_session() as session:
        tag_group_id = tag_data.get("tag_group_id")
        label_name = tag_data.get("label_name")
        if not tag_group_id:
            raise ConflictException(gettext("tag_group_id {} can not be null").format(tag_group_id))

        if check_tag_exists_by_name(label_name, tag_group_id):
            raise ConflictException(gettext("label group not exists").format(label_name))

        if not check_tag_exists_by_group(tag_group_id):
            raise ConflictException(gettext("label already exists").format(tag_group_id))

        tag = TagLabelModel(tag_group_id=tag_data["tag_group_id"], label_name=tag_data["label_name"], space_id=space_id)
        session.add(tag)
        session.flush()
        LOG.info("{} label created ! ".format(tag.label_name))
        if tag:
            count = count_label_in_group(space_id, tag_group_id)

        return TagLabelSchema().dump(tag).data, 200


def list_tag_view(space_id, tag_group_id):
    """标签列表"""
    return list_tag_service(space_id, tag_group_id)


def update_tag_view(space_id, tag_label_id):
    """更新标签名称"""
    tag_data, _ = TagLabelSchema(exclude=("id")).load(request.get_json())
    with sqlalchemy_session() as session:
        tag_group_id = tag_data.get("tag_group_id")
        label_name = tag_data.get("label_name")
        if check_tag_exists_by_name(label_name, tag_group_id):
            raise ConflictException(gettext("label {} is exists in the label group").format(label_name))

        tags = (
            session.query(TagLabelModel)
            .filter(TagLabelModel.space_id == space_id, TagLabelModel.id == tag_label_id)
            .first()
        )

        if not tags:
            raise NotFoundException(gettext("tags with id {} does not exists").format(tags))

        if tag_data.get("label_name"):
            tags.label_name = tag_data.get("label_name")

        session.add(tags)
        session.flush()
        return TagLabelSchema().dump(tags).data, 200


def delete_tag_view(space_id, tag_label_id):
    """删除标签"""
    with sqlalchemy_session() as session:
        tag = (
            session.query(TagLabelModel)
            .filter(TagLabelModel.space_id == space_id, TagLabelModel.id == tag_label_id)
            .first()
        )
        if not tag:
            LOG.info(" tag with id  {} not exists ".format(tag))

        tag.delete()
        session.add(tag)
        return {}, 200
