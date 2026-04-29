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

from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import relationship

from app.models.base import Base


class Area(Base):
    __tablename__ = "zone_area"

    id = Column(String(255), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(255), nullable=False)


class Env(Base):
    __tablename__ = "zone_env"

    id = Column(String(255), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(255), nullable=False)


class AvailableZone(Base):
    __tablename__ = "zone"

    id = Column(String(255), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(255), nullable=False)

    area_id = Column(String(255), nullable=False)
    area = relationship(
        "Area",
        foreign_keys=[area_id],
        primaryjoin="AvailableZone.area_id == Area.id",
        backref="zone"
    )

    env_id = Column(String(255), nullable=False)
    env = relationship(
        "Env",
        foreign_keys=[env_id],
        primaryjoin="AvailableZone.env_id == Env.id",
        backref="zone"
    )
    order = Column(Integer, nullable=True, default=0)
    is_prod = Column(Boolean, nullable=True, default=False)
    available = Column(Boolean, nullable=False)
