# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: view.py
@Software: PyCharm
@Time    : 2022/2/11 10:01 上午
"""
from app.ai_frameworks.schema import AiFrameWorkSchema
from app.ai_frameworks.service import list_ai_frameworks


def list_ai_frameworks_view():
    """列出ai框架"""
    ai_framerworks = list_ai_frameworks()
    if not ai_framerworks:
        return []
    return AiFrameWorkSchema(many=True).dump(ai_framerworks).data, 200
