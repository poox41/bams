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

from app.utils.validator import ViewFuncWarpper
from . import zone_management
from .schema import ZoneSchema
from .zone import (create_platform_zones, delete_platform_zone, list_platform_zones, update_platform_zones)

zone_management.add_url_rule(
    rule="/v1/zones",
    endpoint=u"获取平台所有的可用区",
    view_func=ViewFuncWarpper(
        list_platform_zones,
        description=u"获取平台所有的可用区",
        responses={
            "200": {
                "description": u"获取平台所有的可用区成功",
                "schema": ZoneSchema,
                "opts": {"many": True}
            }
        },
        tags=["zone"]
    ),
    methods=["GET"]
)

zone_management.add_url_rule(
    rule="/v1/zones",
    endpoint=u"创建平台可用区",
    view_func=ViewFuncWarpper(
        create_platform_zones,
        description=u"创建平台可用区",
        responses={
            "200": {
                "description": u"平台可用区创建成功",
                "schema": ZoneSchema,
                "opts": {"many": True}
            }
        },
        tags=["zone"]
    ),
    methods=["POST"]
)

zone_management.add_url_rule(
    rule="/v1/zones",
    endpoint=u"修改平台可用区",
    view_func=ViewFuncWarpper(
        update_platform_zones,
        description=u"修改平台可用区",
        responses={
            "200": {
                "description": u"平台可用区修改成功",
                "schema": ZoneSchema,
                "opts": {"many": True}
            }
        },
        tags=["zone"]
    ),
    methods=["PUT"]
)

zone_management.add_url_rule(
    rule="/v1/zone/<zone_id>",
    endpoint=u"删除平台可用区",
    view_func=ViewFuncWarpper(
        delete_platform_zone,
        description=u"删除平台可用区",
        responses={
            "200": {
                "description": u"平台可用区删除成功",
                "schema": ZoneSchema,
                "opts": {"many": True}
            }
        },
        tags=["zone"]
    ),
    methods=["DELETE"]
)
