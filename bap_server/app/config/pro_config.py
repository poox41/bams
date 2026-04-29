#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/21 下午10:04
"""
from app.config.base_config import Base


class ProdConfig(Base):
    CONFIG_NAME = 'PROD'
