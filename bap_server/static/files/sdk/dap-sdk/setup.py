"""
dap-predict
DAP推理sdk（目前只支持离线sdk）
"""

import argparse
from setuptools import setup
import os
import re
import ast
import sys

_version_re = re.compile(r'__version__\s+=\s+(.*)')
with open('dap_sdk/__init__.py', 'rb') as f:
    version = str(ast.literal_eval(_version_re.search(
        f.read().decode('utf-8')).group(1)))


with open(os.path.join(os.path.dirname(__file__), 'requirements.txt')) as f:
    rv = f.read().splitlines()

BASE_PATH = os.path.dirname(__file__)


setup(
    version=version,
    install_requires=rv
)
