#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: mingbo.xing
@contact: mingbo.xing@daocloud.io
@time: 2022/3/15 8:50 下午
"""

from app.blob.service import gen_download_file_url
from app.utils import file_storage


def gen_enhancement_file_detail(enhancement_temp_path, file_name):
    """获取增强后图片详情
    enhancement_temp_path: 增强任务临时路径
    file_name: 文件名
    """
    data = dict()
    data["filename"] = file_name.replace("enhancement_", "").replace("thumbnail_", "")
    # 图像增强文件存储路径
    data["enhancement_path"] = file_storage.join(enhancement_temp_path, file_name)
    # 原始文件外链
    data["thumbnail_path"] = file_storage.join(enhancement_temp_path, file_name.replace("enhancement", "thumbnail"))
    # 缩略图外链
    data["thumbnail_url"] = gen_download_file_url(data["thumbnail_path"])
    # 图像增强文件外链
    data["enhancement_url"] = gen_download_file_url(data["enhancement_path"])

    return data
