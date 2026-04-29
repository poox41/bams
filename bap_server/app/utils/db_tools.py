# Copyright (c) 2017, DaoCloud
#
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without modification,
# are permitted provided that the following conditions are met:
#
#     * Redistributions of source code must retain the above copyright notice,
#       this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright notice,
#       this list of conditions and the following disclaimer in the documentation
#       and/or other materials provided with the distribution.
#     * Neither the name of csp nor the names of its contributors
#       may be used to endorse or promote products derived from this software
#       without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
# CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
# EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
# PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
# PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
# LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
# NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

# -*- coding: utf-8 -*-
"""
@file:      db_tools.py
@author:    lyn
@contact:   tonylu716@gmail.com
@python:    3.5
@editor:    PyCharm
@create:    2017/7/24 5:36 AM
@description:
        封装令ORM易用的基础工具
"""
from app.storage.database import sqlalchemy_session


def orm_session_control(orm_func):
    """
        控制SQLAlchemy session的动态创建。

    :param orm_func:
    :return:
    """

    def decorator(*args, **kwargs):
        if kwargs.get("session", None) is not None:
            return orm_func(*args, **kwargs)
        else:
            with sqlalchemy_session() as session:
                kwargs["session"] = session
                return orm_func(*args, **kwargs)

    return decorator


class DatabaseAgent:
    """
        封装SQLAlchemy的逻辑做一些db CRUD的工作
    """
    orm_model = None

    def __init__(self, orm_model=None):
        self.orm_model = orm_model if orm_model is not None else self.orm_model

    @orm_session_control
    def get(self, filter_kwargs, just_first_not_all=True, orm_model=None, session=None):
        orm_model = orm_model if orm_model is not None else self.orm_model
        query_result = session.query(orm_model).filter_by(**filter_kwargs)
        if just_first_not_all:
            return query_result.first()
        else:
            return query_result.all()

    @orm_session_control
    def create(self, method_kwargs, need_commit=True, orm_model=None, session=None):
        orm_model = orm_model if orm_model is not None else self.orm_model
        new_orm_instance = orm_model(**method_kwargs)
        session.add(new_orm_instance)
        if need_commit:
            session.commit()
        return new_orm_instance

    @orm_session_control
    def delete(self, filter_kwargs, need_commit=True, orm_model=None, session=None):
        orm_model = orm_model if orm_model is not None else self.orm_model
        for instance in self.get(
                orm_model=orm_model,
                filter_kwargs=filter_kwargs,
                just_first_not_all=False,
                session=session
        ):
            session.delete(instance)
        if need_commit:
            session.commit()

    @orm_session_control
    def update(self, filter_kwargs, method_kwargs,
               need_commit=True, orm_model=None, session=None):
        orm_model = orm_model if orm_model is not None else self.orm_model
        session.query(orm_model).filter_by(**filter_kwargs).update(method_kwargs)
        if need_commit:
            session.commit()
