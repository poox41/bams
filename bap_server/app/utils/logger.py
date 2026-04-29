#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 16/3/5 上午9:33
"""
import logging
import os
import warnings

from app.config.common import config

log_level = logging.DEBUG if not config.PROD else logging.INFO
if os.getenv('APP_LOG_LEVEL', log_level) == "INFO":
    log_level = logging.INFO

logging.basicConfig(level=log_level, format='%(asctime)s %(name)s %(levelname)-8s %(message)s')
logging.getLogger("app").setLevel(log_level)
warnings.simplefilter("once")
logging.getLogger('requests.packages.urllib3.connectionpool').setLevel(logging.ERROR)
logging.getLogger('urllib3.connectionpool').setLevel(logging.ERROR)

if config.PROD:
    logging.getLogger('sqlalchemy.engine').setLevel(logging.ERROR)
    logging.getLogger("requests.packages.urllib3").setLevel(logging.ERROR)
    logging.getLogger('app.utils.requests_log').setLevel(logging.ERROR)


else:
    logging.getLogger('sqlalchemy.engine').setLevel(logging.ERROR)
    logging.getLogger("requests.packages.urllib3").setLevel(logging.ERROR)
    logging.getLogger('app.utils.requests_log').setLevel(logging.ERROR)
