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

import time
import logging
from sqlalchemy import Boolean, Column, orm, String
from sqlalchemy.orm.query import Query
from sqlalchemy.dialects.mysql import DOUBLE
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm.base import _generative
from flask import request
from uuid import uuid4

LOG = logging.getLogger(__name__)


class _Model(object):
    """
    Base Model: 包含了 Model 的共有字段和方法
    """

    created_at = Column(DOUBLE, nullable=False, default=lambda: time.time(), comment="记录创建时间戳")
    updated_at = Column(
        DOUBLE, nullable=False, default=lambda: time.time(), onupdate=lambda: time.time(), comment="记录修改时间戳"
    )
    deleted_at = Column(DOUBLE, nullable=False, default=lambda: time.time(), comment="记录删除时间戳")
    deleted = Column(Boolean, default=False, index=True, comment="记录是否被删除")
    id = Column(String(255), primary_key=True, nullable=False, default=lambda: str(uuid4()), comment="主键")

    def delete(self):
        self.deleted_at = time.time()
        self.deleted = True


class _Query(Query):
    """
    see: https://bitbucket.org/zzzeek/sqlalchemy/wiki/UsageRecipes/PreFilteredQuery
    默认过滤is_deleted 或deleted 为true的记录
    """

    _with_deleted = False

    def get(self, ident):
        # override get() so that the flag is always checked in the
        # DB as opposed to pulling from the identity map. - this is optional.
        return Query.get(self.populate_existing(), ident)

    def __iter__(self):
        return Query.__iter__(self.custom_filter())

    def from_self(self, *ent):
        # override from_self() to automatically apply
        # the criterion too.   this works with count() and
        # others.
        return Query.from_self(self.custom_filter(), *ent)

    def custom_filter(self):
        mzero = self._mapper_zero()
        if mzero is not None:
            if not self._with_deleted:
                # LOG.debug("_with_deleted is not true, add deleted=False")
                if hasattr(mzero.class_, "deleted"):
                    crit = mzero.class_.deleted.is_(False)
                    return self.enable_assertions(False).filter(crit)
        return self

    @_generative(orm.Query._no_statement_condition)
    def with_deleted(self):
        # LOG.debug("change _with_deleted to true")
        self._with_deleted = True

    """
    Base Query: 可以自定义查询方法

    Example:
        User.query.paginate(page=2, per_page=10, error_out=False)
    """

    @_generative(orm.Query._no_statement_condition)
    def paginate(self, limit=10000000, offset=0):
        self._limit = limit
        self._offset = offset


Base = declarative_base(cls=_Model, name="Model")

if not getattr(Base, "query_class", None):
    Base.query_class = _Query
