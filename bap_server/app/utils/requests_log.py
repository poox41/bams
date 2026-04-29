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

import logging
from uuid import uuid4

from requests.adapters import HTTPAdapter

from app.utils.local import thread_local

LOG = logging.getLogger(__name__)


def patch_http_adapter_send():
    old_send_method = HTTPAdapter.send
    def new_send_method(self, request, *args, **kwargs):
        request_uuid = getattr(thread_local, "log_uuid", None)
        if not request_uuid:
            thread_local.log_uuid = request_uuid = str(uuid4())
        LOG.info(
            "Request %s: Method: %s, Url: %s, Headers: %s, Body: %s",
            *(request_uuid, request.method, request.url, request.headers, request.body)
        )
        response = old_send_method(self=self, request=request, *args, **kwargs)
        LOG.info(
            "Response %s: Code: %s, Headers: %s, Body: %s",
            *(request_uuid, response.status_code, response.headers, response.content)
        )
        return response

    HTTPAdapter.send = new_send_method


def log_app(app):
    from flask import request

    @app.before_request
    def log_request():
        request_uuid = getattr(thread_local, "log_uuid", None)
        if not request_uuid:
            thread_local.log_uuid = request_uuid = str(uuid4())
        LOG.info(
            "Request %s: Method: %s, Url: %s, Headers: %s, Body: %s",
            *(request_uuid, request.method, request.url, request.headers, request.get_data())
        )

    @app.after_request
    def log_response(response):
        response.direct_passthrough = False
        request_uuid = getattr(thread_local, "log_uuid", None)
        if not request_uuid:
            thread_local.log_uuid = request_uuid = str(uuid4())
        LOG.info(
            "Response %s: Code: %s, Headers: %s, Body: %s",
            *(request_uuid, response.status_code, response.headers, response.get_data())
        )
        return response
