#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/4/23 下午2:31
"""
# noinspection PyUnresolvedReferences
from .tracing import ScopedSessionTracer, captureException, get_top_span, init_sentry, init_tracer, \
    trace_request_headers

flask_tracer = None
flask_sentry = None


def init_monitor(app):
    global flask_tracer
    global flask_sentry
    flask_tracer = init_tracer(app)
    flask_sentry = init_sentry(app)
