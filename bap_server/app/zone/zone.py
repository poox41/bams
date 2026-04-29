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

from flask import request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import require_platform_admin
from app.storage.database import db, sqlalchemy_session
from app.utils.api_exception import ConflictException, NotFoundException
from app.zone.models import Area, AvailableZone, Env
from .schema import ZoneSchema


def list_platform_zones():
    with sqlalchemy_session() as session:
        zones = session.query(AvailableZone).filter().all()
        zones.sort(key=lambda a: a.order, reverse=False)
        return ZoneSchema(many=True).dump(zones).data, 200


def create_platform_zones():
    require_platform_admin()
    platform_zone_datas, _ = ZoneSchema(many=True).load(request.get_json())

    result_zones = []
    for zone in platform_zone_datas:
        zone_name = zone["name"]

        env_name = zone["env"]["name"]
        area_name = zone["area"]["name"]

        zone_id = str(uuid4())
        area_id = str(uuid4())
        env_id = str(uuid4())

        available = zone["available"]

        if db.session.query(AvailableZone).filter(AvailableZone.name == zone_name).first():
            raise ConflictException(gettext("AvailableZone already exists with name {}").format(zone_name))

        with sqlalchemy_session() as session:
            area = Area(
                id=area_id,
                name=area_name
            )
            session.add(area)
            env = Env(
                id=env_id,
                name=env_name
            )
            session.add(env)
            available_zone = AvailableZone(
                id=zone_id,
                name=zone_name,
                area_id=area_id,
                env_id=env_id,
                available=available
            )
            session.add(available_zone)
            session.flush()

        with sqlalchemy_session() as session:
            result = session.query(AvailableZone).filter(
                AvailableZone.id == zone_id
            ).first()
            zone["id"] = result.id
            zone["env"]["id"] = result.env.id
            zone["area"]["id"] = result.area.id

            result_zones.append(zone)
            session.flush()

    return ZoneSchema(many=True).dump(result_zones).data, 200


def update_platform_zones():
    require_platform_admin()
    platform_zone_datas, _ = ZoneSchema(many=True).load(request.get_json())

    result_zones = []
    for zone in platform_zone_datas:
        zone_name = zone["name"]
        env_name = zone["env"]["name"]
        area_name = zone["area"]["name"]

        zone_id = zone.get("id", None)
        area_id = zone["area"].get("id", None)
        env_id = zone["env"].get("id", None)

        available = zone["available"]
        is_prod = zone["is_prod"]

        if db.session.query(AvailableZone).filter(AvailableZone.name == zone_name, AvailableZone.id != zone_id).first():
            raise ConflictException(gettext("AvailableZone already exists with name {}").format(zone_name))

        with sqlalchemy_session() as session:
            session.query(Area).filter(
                Area.id == area_id
            ).update(dict(
                id=area_id,
                name=area_name
            ))
            session.query(Env).filter(
                Env.id == env_id
            ).update(dict(
                id=env_id,
                name=env_name
            ))
            session.query(AvailableZone).filter(
                AvailableZone.id == zone_id
            ).update(dict(
                id=zone_id,
                name=zone_name,
                available=available,
                is_prod=is_prod
            ))
            session.flush()

        with sqlalchemy_session() as session:
            result = session.query(AvailableZone).filter(
                AvailableZone.id == zone_id
            ).first()
            zone["id"] = result.id
            zone["env"]["id"] = result.env.id
            zone["area"]["id"] = result.area.id
            zone["is_prod"] = result.is_prod
            result_zones.append(zone)
            session.flush()

    return ZoneSchema(many=True).dump(result_zones).data, 200


def delete_platform_zone(zone_id):
    require_platform_admin()

    with sqlalchemy_session() as session:
        zone = session.query(AvailableZone).filter(
            AvailableZone.id == zone_id
        ).first()

        if not zone:
            raise NotFoundException(gettext("zone {} does not exists").format(zone_id))

        area_id = zone.area_id
        env_id = zone.env_id

        area = session.query(Area).filter(
            Area.id == area_id
        ).first()

        env = session.query(Env).filter(
            Env.id == env_id
        ).first()

        zone.delete()
        env.delete()
        area.delete()
        session.add(zone)
        session.add(env)
        session.add(area)
        session.flush()

    return {}, 200
