#!/usr/bin/env python
# -*- encoding: utf-8 -*-

import tensorflow as tf


class DatasetConvert:
    def __init__(self, dataset):
        """图片分类数据转换

        Args:
            dataset ([type]): 数据集目录
        """
        self.dataset = dataset

    def run(self, resize=(224, 224), batch_size=1):
        """
        @dataset: 数据集目录
        """
        train_ds = tf.keras.utils.image_dataset_from_directory(
            self.dataset.dataset_path,
            seed=123,
            validation_split=self.dataset.ratio,
            subset=self.dataset.dataset_type,
            image_size=resize,
            batch_size=batch_size)
        return train_ds
    
if __name__ == "__main__":
    from tf_dataset_cut import DatasetCut
    a = DatasetCut("./demo_dataset")
    c,d = a.run()
    q = DatasetConvert(c)
    print(111, q.run())