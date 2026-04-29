# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:35
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import logging

from app.algorithm_visualize.models import ComponentTypeToCategoryEnum
from app.storage.database import sqlalchemy_session
from app.category.models import CategoryModel
from app.category.schema import CategorySchema

LOG = logging.getLogger(__name__)


def list_category_tree(cat_root_id):
    """分类树"""
    with sqlalchemy_session() as session:
        # 根分类
        root_cat = session.query(CategoryModel).filter(CategoryModel.id == cat_root_id,
                                                       CategoryModel.deleted == False).first()
        if not root_cat:
            return
        root_cat_schema = CategorySchema().dump(root_cat).data

        # 一级分类
        first_cats = session.query(CategoryModel).filter(CategoryModel.parent_id == root_cat.id).all()
        first_schema = CategorySchema(many=True).dump(first_cats).data
        root_cat_schema['children'] = first_schema
        for first_cat in first_schema:
            # 二级分类
            second_cats = session.query(CategoryModel).filter(CategoryModel.parent_id == first_cat["id"]).all()
            second_schema = CategorySchema(many=True).dump(second_cats).data
            first_cat['children'] = second_schema
        return root_cat_schema


def list_category_tree_with_type(cat_root_id, ctype):
    """分类树"""
    with sqlalchemy_session() as session:
        # 根分类
        root_cat = session.query(CategoryModel).filter(CategoryModel.id == cat_root_id,
                                                       CategoryModel.deleted == False).first()
        if not root_cat:
            return
        root_cat_schema = CategorySchema().dump(root_cat).data

        if ctype:
            cids = ComponentTypeToCategoryEnum.value_label.get(ctype)
            # 一级分类
            first_cats = session.query(CategoryModel).filter(CategoryModel.id.in_(cids),
                                                             CategoryModel.parent_id == root_cat.id).all()
            first_schema = CategorySchema(many=True).dump(first_cats).data
            root_cat_schema['children'] = first_schema
            for first_cat in first_schema:
                # 二级分类
                second_cats = session.query(CategoryModel).filter(CategoryModel.parent_id == first_cat["id"]).all()
                second_schema = CategorySchema(many=True).dump(second_cats).data
                first_cat['children'] = second_schema
        else:
            first_cats = session.query(CategoryModel).filter(CategoryModel.parent_id == root_cat.id).all()
            first_schema = CategorySchema(many=True).dump(first_cats).data
            root_cat_schema['children'] = first_schema
            for first_cat in first_schema:
                # 二级分类
                second_cats = session.query(CategoryModel).filter(CategoryModel.parent_id == first_cat["id"]).all()
                second_schema = CategorySchema(many=True).dump(second_cats).data
                first_cat['children'] = second_schema
        return root_cat_schema


def get_category(cat_code):
    """
    function: 获取根分类
    """
    with sqlalchemy_session() as session:
        cat = session.query(CategoryModel).filter_by(code=cat_code, deleted=False).first()
    return cat


def init_category():
    """组件分类信息初始化"""
    with sqlalchemy_session() as session:
        categorys = session.query(CategoryModel).filter().all()
        if not categorys:
            # 组件分类库
            category = CategoryModel(
                id="1",
                name="可视化组件分类库",
                code="KSH0001",
            )
            session.add(category)
            session.flush()
            LOG.info("category {}  created ! ".format(category.name))

            # 一级分类
            category1 = CategoryModel(
                id="2",
                name="数据",
                code="SJ0001",
                parent_id="1"
            )
            session.add(category1)
            session.flush()
            LOG.info("category {}  created ! ".format(category1.name))

            category2 = CategoryModel(
                id="3",
                name="算法",
                code="SF0001",
                parent_id="1"
            )
            session.add(category2)
            session.flush()
            LOG.info("category {}  created ! ".format(category2.name))

            category3 = CategoryModel(
                id="4",
                name="训练",
                code="XL0001",
                parent_id="1"
            )
            session.add(category3)
            session.flush()
            LOG.info("category {}  created ! ".format(category3.name))

            category4 = CategoryModel(
                id="5",
                name="验证",
                code="YZ0001",
                parent_id="1"
            )
            session.add(category4)
            session.flush()
            LOG.info("category {}  created ! ".format(category4.name))

            # 二级分类
            category5 = CategoryModel(
                id="6",
                name="图像分类",
                code="TXFL0001",
                parent_id="4"
            )
            session.add(category5)
            session.flush()
            LOG.info("category {}  created ! ".format(category5.name))

            category6 = CategoryModel(
                id="7",
                name="图像检测",
                code="TXJC0001",
                parent_id="4"
            )
            session.add(category6)
            session.flush()
            LOG.info("category {}  created ! ".format(category6.name))

            category7 = CategoryModel(
                id="8",
                name="图像分类",
                code="TXFL0002",
                parent_id="3"
            )
            session.add(category7)
            session.flush()
            LOG.info("category {}  created ! ".format(category7.name))

            category8 = CategoryModel(
                id="9",
                name="图像检测",
                code="TXJC0002",
                parent_id="3"
            )
            session.add(category8)
            session.flush()
            LOG.info("category {}  created ! ".format(category8.name))

            category9 = CategoryModel(
                id="10",
                name="数据导入",
                code="SJDR0001",
                parent_id="2"
            )
            session.add(category9)
            session.flush()
            LOG.info("category {}  created ! ".format(category9.name))

            category10 = CategoryModel(
                id="11",
                name="数据分割",
                code="SJFG0001",
                parent_id="2"
            )
            session.add(category10)
            session.flush()
            LOG.info("category {}  created ! ".format(category10.name))

            category11 = CategoryModel(
                id="12",
                name="数据转换",
                code="SJZH0001",
                parent_id="2"
            )
            session.add(category11)
            session.flush()
            LOG.info("category {}  created ! ".format(category11.name))

            category12 = CategoryModel(
                id="13",
                name="图像分类验证",
                code="TXFL0003",
                parent_id="5"
            )
            session.add(category12)
            session.flush()
            LOG.info("category {}  created ! ".format(category12.name))

            category13 = CategoryModel(
                id="14",
                name="图像检测验证",
                code="TXJC0003",
                parent_id="5"
            )
            session.add(category13)
            session.flush()
            LOG.info("category {}  created ! ".format(category13.name))
