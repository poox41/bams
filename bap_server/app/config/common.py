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

import os

LOG = logging.getLogger(__name__)
# noinspection PyUnresolvedReferences
from .base_config import str2bool


class Config():
    def __init__(self):
        self.config = None
        self.get_config()

    def get_config(self, config_name=os.getenv("CONFIG_NAME", "DEFAULT")):
        if config_name == 'PROD':
            from .pro_config import ProdConfig
            self.config = ProdConfig()
        elif config_name == 'UNIT_TEST' or config_name == 'TEST':
            from .unit_test_config import UnitTestConfig
            self.config = UnitTestConfig()
        else:
            from .dev_config import DevConfig
            self.config = DevConfig()

        LOG.info("config use: %s", config_name)
        return self

    def __getattr__(self, item):
        return getattr(self.config, item)

    def get_full_path(self, *path):
        return os.path.abspath(os.path.join(self.config.MAIN_DIRECTORY, *path))

    def get_static_file_full_path(self, *path):
        return os.path.abspath(os.path.join(self.config.STATIC_DIR, *path))


config = Config()
