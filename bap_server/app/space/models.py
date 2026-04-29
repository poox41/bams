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

from uuid import uuid4

from sqlalchemy import Column, Integer, String, Text, UniqueConstraint, BigInteger
from sqlalchemy.dialects.mysql import DOUBLE
from sqlalchemy.orm import relationship

from app.models.base import Base

USER_SPACE_ROLE_ADMIN = "space_admin"
USER_SPACE_ROLE_MEMBER = "space_member"


class SpaceUserRelationship(Base):
    __tablename__ = "space_user"

    id = Column(Integer, primary_key=True, autoincrement=True, default=0)

    space_id = Column(String(255), nullable=False, primary_key=True)
    space = relationship("Space", foreign_keys=[space_id], primaryjoin="SpaceUserRelationship.space_id == Space.id")

    user_id = Column(String(255), nullable=False, primary_key=True)

    role = Column(String(255), nullable=False, default=USER_SPACE_ROLE_MEMBER)

    space_role_id = Column(BigInteger, nullable=False, default=2)
    space_role = relationship(
        "Role", foreign_keys=[space_role_id], primaryjoin="SpaceUserRelationship.space_role_id" " == Role.id"
    )


class SpaceBasic(Base):
    __tablename__ = "space"
    __table_args__ = (UniqueConstraint("id", "short_name"),)
    id = Column(String(255), primary_key=True, default=lambda: str(uuid4()))
    # 新增一字段, 简称由英文和数字组成
    short_name = Column(String(255), doc="简称", nullable=True, primary_key=True, comment="项目组名")

    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    cpu = Column(DOUBLE, nullable=False)
    memory = Column(DOUBLE, nullable=False)
    gpu = Column(DOUBLE, nullable=False)
    task_count = Column(Integer, default=0, nullable=False)

    organization_id = Column(String(255), nullable=False, comment="组织id")
    organization = relationship(
        "Organization",
        foreign_keys=[organization_id],
        primaryjoin="Organization.id == SpaceBasic.organization_id",
        backref="spaces",
    )


class Space(SpaceBasic):
    users = relationship(
        "User",
        secondary="space_user",
        primaryjoin="SpaceBasic.id==SpaceUserRelationship.space_id",
        secondaryjoin="SpaceUserRelationship.user_id==User.id",
    )
    user_count = 0
