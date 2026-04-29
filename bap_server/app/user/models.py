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
from uuid import uuid4

from sqlalchemy import Boolean, Column, String, UniqueConstraint
from sqlalchemy.dialects.mysql import DOUBLE
from sqlalchemy.orm import relationship

from app.models.base import Base

USER_PLATFORM_ADMIN = "platform_admin"
USER_PLATFORM_USER = "platform_member"


class User(Base):
    __tablename__ = "user"
    __table_args__ = (UniqueConstraint("id", "username"),)

    id = Column(String(255), primary_key=True, default=lambda: str(uuid4()))

    username = Column(String(255), primary_key=True, comment="用户名")
    password = Column(String(255), nullable=False, comment="密码")

    phone_number = Column(String(255), nullable=True, comment="手机号")
    email = Column(String(255), comment="邮箱")

    company_name = Column(String(255), comment="企业")

    platform_role = Column(String(255), nullable=False, default=USER_PLATFORM_USER, comment="角色")

    is_frozen = Column(Boolean, nullable=False, default=False, comment="是否禁用")
    locale = Column(String(255), default="zh_CN", comment="语言")
    timezone = Column(String(255), default="Asia/Shanghai", comment="时区")
    registry_location = Column(String(255), default="dsp", comment="仓库地址")

    spaces = relationship(
        "Space",
        secondary="space_user",
        primaryjoin="User.id==SpaceUserRelationship.user_id",
        secondaryjoin="SpaceUserRelationship.space_id==Space.id",
    )

    agreement = Column(Boolean, nullable=True, default=False, comment="审批同意")
    agree_time = Column(DOUBLE, nullable=True, default=lambda: time.time(), comment="审批时间")
    oauth2_info_completed = Column(Boolean, nullable=False, default=False)

    @property
    def name(self):
        return self.username

    @property
    def enabled(self):
        return not self.is_frozen

    @enabled.setter
    def enabled(self, value):
        self.is_frozen = not value


class UserApiToken(Base):
    __tablename__ = "user_api_token"
    name = Column(String(255), primary_key=True, comment="token")
    user_id = Column(String(255), primary_key=True)
    created_at = Column(DOUBLE, nullable=False, default=lambda: time.time())
    updated_at = Column(DOUBLE, nullable=False, default=lambda: time.time())
