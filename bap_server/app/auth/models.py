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

from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.mysql import DOUBLE

from app.models.base import Base


class AccessToken(Base):
    __tablename__ = "access_token"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="token id")
    token = Column(String(255), nullable=False, default=lambda: str(uuid4()), comment="token 值")
    service_id = Column(String(255), nullable=False, comment="服务id")


class UserToken(Base):
    __tablename__ = "t_ucs_user_token"

    name = Column(String(255), comment="token")
    user_id = Column(String(128), primary_key=True)
    expired_at = Column(DOUBLE, nullable=False, default=0, comment="到期时间")
    renewal_at = Column(DOUBLE, nullable=False, default=0, comment="上次续期时间")


class OAuthUserRel(Base):
    __tablename__ = "t_ucs_oauth_user"
    oauth_user_id = Column(String(255), default="", comment="oauth_user_id")
    oauth_type = Column(String(128), default="", comment="第三方类型")
    user_id = Column(String(255), default="", comment="dap用户id")
    local_token = Column(String(2000), nullable=False, default='', comment="dap token")
    access_token = Column(String(2000), nullable=False, default='', comment="第三方登录access_token")
    refresh_token = Column(String(2000), nullable=False, default='', comment="第三方登录refresh_token")
    expires_in = Column(DOUBLE, nullable=False, default='', comment="access_token 过期时间")
    refresh_expires_in = Column(DOUBLE, nullable=False, default='', comment="refresh_token 过期时间")
    token_type = Column(String(128), nullable=False, default='', comment="token 类型")
    id_token = Column(String(2000), nullable=False, default='', comment="id token")