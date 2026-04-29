#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
copy from: https://github.com/DaoCloud/dcs_captain/blob/master/tests/unit_tests/test_base_model.py
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/14 下午3:38
"""

import logging
from uuid import uuid4

from sqlalchemy import Column, String, VARCHAR

from app.models.base import Base
from app.storage.database import db, global_sqlalchemy_session, sqlalchemy_session
from app.unit_tests.common import BaseTestCase

from flask_babel import Babel, lazy_gettext as gettext

LOG = logging.getLogger(__name__)


class ModelForTest(Base):
    __tablename__ = "model_for_test"

    case_id = Column(String(255), primary_key=True, default=lambda: str(uuid4()))
    case_name = Column(VARCHAR(125))

    def __init__(self, case_name):
        self.case_name = case_name


class TestBaseModel(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        db.create_all()
        db.session.remove()
        with sqlalchemy_session() as session:
            session.query(ModelForTest).delete()

    def test_create(self):
        m = ModelForTest("test create")
        db.session.add(m)
        db.session.commit()

        self.assertIsNotNone(m)

        m = db.session.query(ModelForTest).filter_by(case_id=m.case_id).first()
        self.assertIsNotNone(m)
        self.assertEqual(m.case_name, "test create")

    def test_create_emoji(self):
        m = ModelForTest("test 😄 create")
        db.session.add(m)
        db.session.commit()

        self.assertIsNotNone(m)

        m = db.session.query(ModelForTest).filter_by(case_id=m.case_id).first()
        self.assertIsNotNone(m)
        self.assertEqual(m.case_name, "test 😄 create")

    def test_delete(self):
        m = ModelForTest("test delete")
        db.session.add(m)
        db.session.commit()
        case_id = m.case_id

        # fake delete
        m.delete()
        db.session.add(m)
        db.session.commit()
        result = db.session.query(ModelForTest).filter_by(case_id=m.case_id).first()
        self.assertIsNone(result)
        result = db.session.query(ModelForTest).filter_by(case_id=m.case_id).with_deleted().first()
        self.assertIsNotNone(result)

        # delete
        self.id__delete = db.session.query(ModelForTest).filter_by(case_id=case_id).delete()
        db.session.commit()
        result = db.session.query(ModelForTest).filter_by(case_id=case_id).first()
        self.assertIsNone(result)


class TestSession(BaseTestCase):
    def test_with_session(self):
        self.create_test_app()
        db.create_all()
        db.session.query(ModelForTest).delete()

        with sqlalchemy_session() as session:
            m = ModelForTest("test_session")
            session.add(m)
        m_id = m.case_id
        self.assertIsNotNone(m_id)
        m = db.session.query(ModelForTest).filter_by(case_id=m_id).first()
        self.assertIsNotNone(m)
        self.assertEqual(m.case_name, "test_session")

    def test_deep_with_session(self):
        m_ids = []

        def create_obj(session):
            m = ModelForTest("test_session")
            session.add(m)
            return m

        with sqlalchemy_session() as s1:
            m0 = create_obj(s1)
            self.assertIsNone(m0.case_id)
            s1.flush()
            self.assertIsNotNone(m0.case_id)
            with sqlalchemy_session() as s2:
                m1 = create_obj(s2)
            with sqlalchemy_session() as s2:
                m2 = create_obj(s2)
            self.assertIsNotNone(m1.case_id)
            m_ids.append(m1.case_id)
            m_ids.append(m2.case_id)
        db.session.commit()
        m_ids.append(m0.case_id)
        self.assertEqual(len(m_ids), 3)
        for m_id in m_ids:
            m = db.session.query(ModelForTest).filter_by(case_id=m_id).first()
            self.assertIsNotNone(m)
            self.assertEqual(m.case_name, "test_session")

    def test_deep_with_session_raise(self):
        def create_obj(session):
            m = ModelForTest("test_deep_with_session_raise")
            session.add(m)
            return m

        try:
            with sqlalchemy_session() as s1:
                m0 = create_obj(s1)
                s1.flush()
                self.assertIsNotNone(m0.case_id)
                with sqlalchemy_session() as s2:
                    m1 = create_obj(s2)
                    s1.flush()
                    self.assertIsNotNone(m1.case_id)
                    objs = db.session.query(ModelForTest).filter_by(case_name="test_deep_with_session_raise").all()
                    self.assertEqual(len(objs), 2)
                    raise Exception(gettext("test_deep_with_session_raise"))
        except Exception as e:
            self.assertEqual("test_deep_with_session_raise", str(e))
        objs = db.session.query(ModelForTest).filter_by(case_name="test_deep_with_session_raise").all()
        self.assertEqual(len(objs), 0)

    def test_deep_with_session_raise_catch(self):
        def create_obj(session):
            m = ModelForTest("test_deep_with_session_raise_catch")
            session.add(m)
            return m

        with sqlalchemy_session() as s1:
            m0 = create_obj(s1)
            s1.flush()
            self.assertIsNotNone(m0.case_id)
            try:
                with sqlalchemy_session() as s2:
                    m1 = create_obj(s2)
                    s1.flush()
                    self.assertIsNotNone(m1.case_id)
                    objs = db.session.query(ModelForTest).filter_by(
                        case_name="test_deep_with_session_raise_catch").all()
                    self.assertEqual(len(objs), 2)
                    raise Exception(gettext("test_deep_with_session_raise_catch"))
            except Exception as e:
                self.assertEqual("test_deep_with_session_raise_catch", str(e))
                self.assertIsNotNone(m0.case_id)
                objs = db.session.query(ModelForTest).filter_by(
                    case_name="test_deep_with_session_raise_catch").all()
                self.assertEqual(len(objs), 1)
        self.assertIsNotNone(m0.case_id)
        objs = db.session.query(ModelForTest).filter_by(case_name="test_deep_with_session_raise_catch").all()
        self.assertEqual(len(objs), 1)

    def test_deep_with_session_commit_manually(self):
        def create_obj(session):
            m = ModelForTest("test_deep_with_session_commit_manually")
            session.add(m)
            return m

        with sqlalchemy_session() as s1:
            m0 = create_obj(s1)
            s1.flush()
            self.assertIsNotNone(m0.case_id)
            try:
                with sqlalchemy_session() as s2:
                    with global_sqlalchemy_session() as s3:
                        m1 = create_obj(s3)
                        # TODO fixme . there will commit to db,it can select by other new session,but can not see in this scoped session(in s1,s2)
                        s3.commit()
                    self.assertIsNotNone(m1.case_id)
                    m3 = create_obj(s2)
                    s1.flush()
                    self.assertIsNotNone(m3.case_id)
                    objs = db.session.query(ModelForTest).filter_by(
                        case_name="test_deep_with_session_commit_manually").all()
                    self.assertEqual(len(objs), 2)
                    raise Exception(gettext("test_deep_with_session_commit_manually"))
            except Exception as e:
                self.assertEqual("test_deep_with_session_commit_manually", str(e))
                self.assertIsNotNone(m0.case_id)
                objs = db.session.query(ModelForTest).filter_by(
                    case_name="test_deep_with_session_commit_manually").all()
                # m0 ,TODO fixme can not see m1
                self.assertEqual(len(objs), 1)
        self.assertIsNotNone(m0.case_id)
        objs = db.session.query(ModelForTest).filter_by(case_name="test_deep_with_session_commit_manually").all()
        # can see m0,m1
        self.assertEqual(len(objs), 2)

    def test_top_with_session_raise(self):
        def create_obj(session):
            m = ModelForTest("test_top_with_session_raise")
            session.add(m)
            return m

        try:
            with sqlalchemy_session() as s1:
                m0 = create_obj(s1)
                s1.flush()
                self.assertIsNotNone(m0.case_id)
                with sqlalchemy_session() as s2:
                    m1 = create_obj(s2)
                    s1.flush()
                    self.assertIsNotNone(m1.case_id)
                    objs = db.session.query(ModelForTest).filter_by(case_name="test_top_with_session_raise").all()
                    self.assertEqual(len(objs), 2)
                raise Exception(gettext("test_top_with_session_raise"))
        except Exception as e:
            self.assertEqual("test_top_with_session_raise", str(e))
        db.session.commit()
        objs = db.session.query(ModelForTest).filter_by(case_name="test_top_with_session_raise").all()
        self.assertEqual(len(objs), 0)

    def test_session_close(self):
        db.session.close()
        with sqlalchemy_session() as session:
            m = ModelForTest("test_close_session")
            session.add(m)
        db.session.commit()
        m_id = m.case_id
        self.assertIsNotNone(m_id)
        m = db.session.query(ModelForTest).filter_by(case_id=m_id).first()
        self.assertIsNotNone(m)
        self.assertEqual(m.case_name, "test_close_session")
