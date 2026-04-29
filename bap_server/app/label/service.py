# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: service.py
@Software: PyCharm
@Time    : 2021/12/28 11:03 上午
"""
from flask import request
from sqlalchemy import func

from app.label.models import TagGroupModel, TagLabelModel
from app.label.schema import TagGroupSchema
from app.storage.database import sqlalchemy_session
from app.utils.common import PaginationHandler


def check_label_exists_by_name(space_id, group_name):
    """
    标签组重名校验
    Args:
        space_id:
        group_name:

    Returns:

    """
    with sqlalchemy_session() as session:
        label = session.query(TagGroupModel).filter(TagGroupModel.label_group_name == group_name,
                                                    TagGroupModel.space_id == space_id).first()
        return True if label else False


def check_tag_exists_by_name(label_name, tag_group_id):
    """标签重名校验"""
    with sqlalchemy_session() as session:
        obj = session.query(TagLabelModel).filter(TagLabelModel.label_name == label_name,
                                                  TagLabelModel.tag_group_id == tag_group_id).first()
        return obj


def check_tag_exists_by_group(tag_group_id):
    """校验标签组id是否在标签组"""
    with sqlalchemy_session() as session:
        group = session.query(TagGroupModel).filter(TagGroupModel.id == tag_group_id).first()
        return True if group else False


def count_label_in_group(space_id, tag_group_id):
    """统计标签组下的标签个数"""
    with sqlalchemy_session() as session:
        labels = session.query(TagLabelModel).filter(TagLabelModel.space_id == space_id,
                                                     TagLabelModel.tag_group_id == tag_group_id).all()
        count = len(labels)

    with sqlalchemy_session() as session:
        group = session.query(TagGroupModel).filter(TagGroupModel.space_id == space_id,
                                                    TagGroupModel.id == tag_group_id).first()
        group.label_count = count

        return count


def list_label_group(space_id, paginated=True):
    """列出标签组"""
    with sqlalchemy_session() as session:
        label_group_name = request.args.get("label_group_name")
        if label_group_name:
            label = session.query(TagGroupModel).filter(TagGroupModel.space_id == space_id,
                                                        TagGroupModel.label_group_name.ilike('%{}%'.format(
                                                            label_group_name.replace("%", "\%")))).from_self().order_by(
                TagGroupModel.created_at.desc())
        else:
            label = session.query(TagGroupModel).filter(TagGroupModel.space_id == space_id).order_by(
                TagGroupModel.created_at.desc())

        if paginated:
            data = PaginationHandler(label)
        else:
            data = label.all()
        return data


def list_tag_service(space_id, tag_group_id, paginated=True):
    """标签列表"""
    with sqlalchemy_session() as session:
        label_name = request.args.get("label_name")
        if label_name:
            tag = session.query(TagLabelModel).filter(TagLabelModel.space_id == space_id,
                                                      TagLabelModel.tag_group_id == tag_group_id,
                                                      TagLabelModel.label_name.ilike('%{}%'.format(
                                                          label_name.replace("%", "\%"))))
        else:
            tag = session.query(TagLabelModel).filter(TagLabelModel.space_id == space_id,
                                                      TagLabelModel.tag_group_id == tag_group_id)
            if tag:
                count_label_in_group(space_id, tag_group_id)

        if paginated:
            data = PaginationHandler(tag)
        else:
            data = tag.all()
        return data
