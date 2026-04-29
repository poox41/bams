#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/21 下午9:59
"""

import os

from app.config.dev_config import DevConfig


class UnitTestConfig(DevConfig):
    CONFIG_NAME = 'TEST'
    DATABASE_MYSQL_URL = os.getenv("DATABASE_MYSQL_URL", "root:dangerous@127.0.0.1:3306/dap_unit_test")
    DATABASE_URL = os.getenv("DATABASE_URL", f"mysql+pymysql://{DATABASE_MYSQL_URL}?charset=utf8mb4")
