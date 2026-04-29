#!/usr/bin/env python
# -*- encoding: utf-8 -*-

import os


class DatasetImport:
    def __init__(self):
        """图片分类数据导入"""

    def run(self, dataset_path):
        """获取数据集
        @dataset: 数据集目录
        """
        if not os.path.exists(dataset_path):
            raise RuntimeError("dataset path not found")
        else:
            # 兼容平台生成数据集
            image_path = os.path.join(dataset_path, "image")
            if os.path.exists(os.path.join(dataset_path, "image")):
                return image_path
            return dataset_path
