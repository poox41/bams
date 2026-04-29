#!/usr/bin/env python
# -*- encoding: utf-8 -*-

"""@doc_start
{
    "run_params": [
        {
            "name": "split_ratio",
            "index": 1,
            "help": "分割比例",
            "default": 0.8,
            "field": "input",
            "required": false
        }
    ],
    "input_params": [
        {
            "name": "dataset_import",
            "index": 1,
            "type": "Dataset",
            "help": "接收数据集",
            "required": true
        }
    ],
    "output_params": [
        {
            "name": "dataset_train",
            "index": 1,
            "type": "Dataset",
            "help": "训练数据集",
            "required": true
        },
        {
            "name": "dataset_validation",
            "index": 2,
            "type": "Dataset",
            "help": "验证数据集",
            "required": true
        }
    ]
}
@doc_end"""

import os
import logging
import torch
import torchvision
from torch.utils.data import dataset


class DatasetCut:
    def __init__(self, dataset_path):
        """图片分类数据拆分
        Args:
            dataset_dir ([type]): 数据集目录
        """
        self.dataset_path = dataset_path

    def run(self, split_ratio=0.8):
        """
        @dataset: 数据集目录
        """
        # 先检查数据集目录是否已经分配了验证集
        train_dir = os.path.join(self.dataset_path, "train")
        val_dir = os.path.join(self.dataset_path, "valid")
        if os.path.exists(train_dir) and os.path.exists(val_dir):
            return torchvision.datasets.ImageFolder(train_dir), torchvision.datasets.ImageFolder(val_dir)
        else:
            # 没有分配则使用sklearn来分配验证和测试集
            whole_set = torchvision.datasets.ImageFolder(self.dataset_path)
            length = len(whole_set)
            train_size = int((split_ratio) * length)
            validate_size = length - train_size
            logging.info("train: {}, val: {}".format(train_size, validate_size))
            train_set, validate_set = torch.utils.data.random_split(whole_set, [train_size, validate_size])
            return train_set, validate_set
