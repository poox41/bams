# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/3/17 下午8:44
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""

import json
import logging
import tensorflow as tf


class Validation:
    def __init__(self, dataset, model):
        """初始化训练对象方法

        Args:
            model (Model): 模型
            dataset (str): 训练数据集目录
        """
        self.model = model
        self.dataset = dataset

    def run(self):
        """执行验证"""
        top1_accuracy = tf.keras.metrics.SparseCategoricalAccuracy(name="top1_accuracy")
        top5_accuracy = tf.keras.metrics.SparseTopKCategoricalAccuracy(k=5, name="top5_accuracy")
        for i, (test_images, test_labels) in enumerate(self.dataset):
            pred = self.model(test_images, training=False)
            top1_accuracy.update_state(test_labels, pred)
            top5_accuracy.update_state(test_labels, pred)
        top1_acc = top1_accuracy.result().numpy()
        top5_acc = top5_accuracy.result().numpy()
        top1_accuracy.reset_states()
        top5_accuracy.reset_states()
        logging.info("Test ACC. Top-1: %.8f, Top-5: %.8f" % (top1_acc, top5_acc))

        result = {"accuracy": top1_acc}
        with open("/workspace/result/result.json", "w") as f:
            json.dump(result, f)
        return top1_acc, top5_acc


if __name__ == "__main__":
    from dataset_4 import Dataset as Dataset4
    from dataset_5 import Dataset as Dataset5
    a = Dataset4("./demo_dataset")
    c,d = a.run()
    d2 = Dataset5(c).run()
    model = tf.keras.models.load_model("./savedmodel")
    q = Validation(d2, model)
    print(111,q.run())