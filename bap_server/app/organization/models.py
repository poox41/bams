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

from sqlalchemy import Column, Integer, String, Text, UniqueConstraint, Boolean
from sqlalchemy.dialects.mysql import DOUBLE
from sqlalchemy.orm import relationship

from app.models.base import Base
import time

USER_ORGANIZATION_ROLE_ADMIN = "organization_admin"
USER_ORGANIZATION_ROLE_MEMBER = "organization_member"


class Organization(Base):
    __tablename__ = "organization"
    __table_args__ = (UniqueConstraint("id", "short_name"),)
    short_name = Column(String(255), doc="简称", nullable=True, primary_key=True, comment="租户")

    name = Column(String(255), nullable=False, comment="租户名")
    description = Column(Text, default="", comment="描述")


class OrganizationUserRelationship(Base):
    __tablename__ = "organization_user"

    id = Column(Integer, primary_key=True, autoincrement=True, default=0)

    organization_id = Column(String(255), nullable=False, primary_key=True)
    organization = relationship(
        "Organization",
        foreign_keys=[organization_id],
        primaryjoin="Organization.id == OrganizationUserRelationship.organization_id",
    )

    user_id = Column(String(255), nullable=False, primary_key=True)
    user = relationship("User", foreign_keys=[user_id], primaryjoin="User.id == OrganizationUserRelationship.user_id")

    role = Column(String(255), nullable=False, default=USER_ORGANIZATION_ROLE_MEMBER)
