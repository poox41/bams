#!/usr/bin/env python
# -*- encoding: utf-8 -*-

class DatasetCut:
    def __init__(self, dataset_path):
        """图片分类数据拆分

        Args:
            dataset_dir ([type]): 数据集目录
        """
        self.dataset_path = dataset_path
        self.split_ratio = None

    def run(self, split_ratio=0.8):
        """
        @dataset: 数据集目录
        """
        self.split_ratio = split_ratio

        return _Dataset(self.dataset_path, "training", split_ratio), _Dataset(self.dataset_path, "validation", 1 - split_ratio)
    
class _Dataset:
    def __init__(self, dataset_path, t, ratio):
        """图片分类数据拆分子类
        """
        self.dataset_path = dataset_path
        self.dataset_type = t
        self.ratio = ratio
    
    
if __name__ == "__main__":
    a = DatasetCut("./demo_dataset")
    c,d = a.run()
    print(c.__dict__)
    print(111,c,d)