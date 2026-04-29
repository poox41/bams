#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/4/23 下午4:22
"""

import logging

import opentracing

from app.config.common import config
import app.metrics.sqlalchemy_opentracing as sqlalchemy_opentracing
from .flask_tracer import FlaskTracer

LOG = logging.getLogger(__name__)

flask_tracer = None
sentry = None


def _init_jaeger_trace(service_name=config.SERVICE_NAME):
    # jaeger_client is shit ...it not work with pyinstall
    from jaeger_client import Config
    from jaeger_client.metrics.prometheus import PrometheusMetricsFactory
    _jaeger_config = Config(
        config={
            'sampler': {'type': config.TRACER_REPORTING_SAMPLER, 'param': config.TRACER_REPORTING_PAEAM, },
            "local_agent": {
                "reporting_host": config.TRACER_REPORTING_HOST,
                "reporting_port": config.TRACER_REPORTING_PORT
            }
        },
        service_name=service_name,
        validate=True,
        metrics_factory=PrometheusMetricsFactory(namespace=service_name)
    )
    # this call also sets opentracing.tracer
    _jaeger_config.initialize_tracer()


def captureException():
    global flask_sentry
    try:
        from app.metrics.monitor import flask_sentry
        flask_sentry.captureException()
    except:
        LOG.exception(f"flask_sentry captureException error: ")


def init_sentry(app):
    if config.SENTRY_KEY:
        try:
            global sentry
            from raven.contrib.flask import Sentry
            app.config["SENTRY_CONFIG"] = {
                'environment': config.CONFIG_NAME,
                'site': app.name,
            }
            sentry = Sentry(app, dsn=config.SENTRY_KEY)
            return sentry
        except:
            LOG.exception("init sentry trace fail,closed sentry tracer")
    return sentry


def init_tracer(app):
    if not config.TRACER:
        return
    try:
        _init_jaeger_trace(app.name.replace('-', '_'))
        if config.TRACER_REQUEST:
            global flask_tracer
            # Trace All Requests. docs: https://github.com/opentracing-contrib/python-flask
            flask_tracer = FlaskTracer(opentracing.tracer, True, app)
        if config.TRACER_ORM:
            from app.storage.database import db
            @app.after_request
            def after_clean(resp, *args, **kwargs):
                ScopedSessionTracer.close_all(db.session)
                return resp
    except:
        # if init trace failed ,close tracer
        config.TRACER = False
        LOG.exception("init trace fail,closed tracer")


def get_top_span():
    opentracing_span = None
    if flask_tracer:
        opentracing_span = flask_tracer.get_span()
    return opentracing_span


def trace_request_headers(headers=None, span=None):
    if not config.TRACER_REQUEST_CALL:
        return headers
    try:
        if not span:
            span = get_top_span()
        if not span:
            return headers
        if not headers:
            headers = {}
        text_carrier = {}
        opentracing.tracer.inject(span.context, opentracing.Format.TEXT_MAP, text_carrier)
        for k, v in text_carrier.items():
            headers[k] = v
    except:
        LOG.exception("trace request error")
        return
    return headers


class ScopedSessionTracer():
    '''
    usage:
        #start :
        ScopedSessionTracer.before_session(session)
        ScopedSessionTracer.before_session(session)
        ScopedSessionTracer.before_session(session)

        #stop
        ScopedSessionTracer.after_session(self.session, result)
        ScopedSessionTracer.after_session(self.session, result)
        ScopedSessionTracer.after_session(self.session, result)

        #make sure close span
        ScopedSessionTracer.close_all(self.session)

    '''
    _current_spans = '_current_spans'
    _sqlalchemy_tracer = None

    @classmethod
    def _get_sqlalchemy_tracer(cls):
        from app.storage.database import db
        if not cls._sqlalchemy_tracer:
            sqlalchemy_opentracing.init_tracing(flask_tracer, False)
            sqlalchemy_opentracing.register_engine(db.engine)
            cls._sqlalchemy_tracer = sqlalchemy_opentracing
        return cls._sqlalchemy_tracer

    @classmethod
    def get_span(cls, session):
        return cls._get_parent_span(session)

    @classmethod
    def _get_parent_span(cls, session):
        span = None
        if not hasattr(session, cls._current_spans):
            return span
        current_spans = getattr(session, cls._current_spans)
        if current_spans:
            span = current_spans[-1]
        return span

    @classmethod
    def _set_span(cls, session, span):
        if not hasattr(session, cls._current_spans):
            setattr(session, cls._current_spans, [])
        getattr(session, cls._current_spans).append(span)
        return span

    @classmethod
    def before_session(cls, scoped_session, transaction, operation_name="scoped_session"):
        span = None
        if config.TRACER_ORM:
            try:
                parent_span = cls._get_parent_span(scoped_session)
                if not parent_span:
                    parent_span = get_top_span()
                    span = opentracing.tracer.start_span(operation_name="session", child_of=parent_span)
                else:
                    span = opentracing.tracer.start_span(operation_name=operation_name, child_of=parent_span)
                cls._set_span(scoped_session, span)
                # trace all queries
                if config.TRACER_ORM_QUERY:
                    cls._get_sqlalchemy_tracer().set_parent_span(transaction.session, span)
            except:
                LOG.exception("trace session start span error")
        return span

    @classmethod
    def after_session(cls, scoped_session, result=True):
        if config.TRACER_ORM:
            try:
                parent_span = cls._get_parent_span(scoped_session)
                if parent_span is not None:
                    parent_span.set_tag("result", result)
                    parent_span.finish()
                    getattr(scoped_session, cls._current_spans).pop()
                    return True
            except:
                LOG.exception("trace session close span error")
                return False
        return False

    @classmethod
    def close_all(cls, session, result=False):
        while cls.after_session(session, result):
            pass
