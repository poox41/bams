#!/usr/bin/env python
# -*- encoding: utf-8 -*-

import os
import tensorflow as tf

os.environ['TF_CPP_MIN_LOG_LEVEL'] ='2'


class Train:
    def __init__(self, net, dataset):
        """初始化训练对象方法

        Args:
            model (cls Model): 模型网络
            dataset (str): 训练数据集目录
        """
        self.net = net
        self.dataset = dataset

    def run(self, epochs):
        """执行训练"""

        self.net.compile(optimizer='adam',
                loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=False),
                metrics=['accuracy'])
        history = self.net.fit(self.dataset,epochs=epochs)
        self.net.save('/workspace/result')
        return self.net
