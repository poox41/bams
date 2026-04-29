#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/6/6 下午1:26
"""
from flask import Blueprint, g, jsonify, request
from flask_babel import Babel, lazy_gettext as _

from app.config.common import config
from app.utils.validator import ViewFuncWarpper

i18n_management = Blueprint("i18n_management", __name__)


def get_message():
    print(_(u'log Value: %(value)s', value=66))
    return jsonify(_(u'Dsp Value: %(value)s', value=66))


i18n_management.add_url_rule(
    rule="/v1/i18n/test",
    view_func=ViewFuncWarpper(
        get_message,
        description=u"i18n 测试",
        responses={
            "201": {
                "description": "i18n 测试"
            }
        },
        tags=["user"]
    ),
    methods=["GET"]
)


def i18n(app):
    app.config['BABEL_TRANSLATION_DIRECTORIES'] = config.I18N_DIR
    app.config['BABEL_DEFAULT_LOCALE'] = config.I18N_DEFAULT_LOCALE
    babel = Babel(app)

    @babel.localeselector
    def get_locale():
        # if a user is logged in, use the locale from the user settings
        user = getattr(g, 'user', None)
        if user is not None:
            return getattr(user, 'locale')
        # otherwise try to guess the language from the user accept
        # header the browser transmits.  We support de/fr/en in this
        # example.  The best match wins.
        brower_languages = request.accept_languages.best_match(['en', 'zh_CN'])
        if brower_languages:
            return brower_languages
        return 'zh_CN'

    @babel.timezoneselector
    def get_timezone():
        user = getattr(g, 'user', None)
        if user is not None:
            return user.timezone

    return babel
