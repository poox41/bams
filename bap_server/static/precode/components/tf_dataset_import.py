#!/usr/bin/env python
# -*- encoding: utf-8 -*-

import os
import tensorflow as tf

# 判断当前环境是否有gpu可用, 若有则初始化device为gpu类型, 默认使用cpu
# 注意: 初始化device必须在当前训练最开始导入tf时候初始化
gpus = tf.config.list_physical_devices("GPU")
if gpus:
    gpu0 = gpus[0]  # 如果有多个GPU，仅使用第0个GPU
    tf.config.experimental.set_memory_growth(gpu0, True)  # 设置GPU显存用量按需使用


class DatasetImport:
    def __init__(self):
        """数据导入
        """
        
    def run(self, dataset_path):
        """获取数据集
        @dataset: 数据集目录
        """
        if not os.path.exists(dataset_path):
            raise RuntimeError("dataset path not found")
        else:
            return dataset_path
    

