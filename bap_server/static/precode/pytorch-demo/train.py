#!/usr/bin/env python
# -*- encoding: utf-8 -*-

import logging
import sys

logging.basicConfig(stream=sys.stdout)
logging.getLogger().setLevel(logging.INFO)


def f1():
    """数据导入"""
    from dataset_1 import Dataset as D1

    d1_run_dataset_path = "/workspace/dataset"

    d1 = D1()
    d1_out_dataset_path = d1.run(d1_run_dataset_path)
    return d1_out_dataset_path


def f2(dataset_path):
    """数据分割"""
    from dataset_2 import Dataset as D2

    d2_run_split_ratio = 0.8

    d2 = D2(dataset_path=dataset_path)
    train_dataset, val_dataset = d2.run(split_ratio=d2_run_split_ratio)
    return train_dataset, val_dataset


def f3(dataset):
    """数据转换"""
    from dataset_3 import Dataset as D3

    d3_run_resize = 224
    d3_run_resize_type = "center"
    d3_run_mean = "0.485,0.456,0.406"
    d3_run_std = "0.229,0.224,0.225"

    d3 = D3(dataset=dataset)
    dataset = d3.run(resize=d3_run_resize, resize_type=d3_run_resize_type, mean=d3_run_mean, std=d3_run_std)
    return dataset


def f4(dataset):
    """数据转换"""
    from dataset_3 import Dataset as D3

    run_resize = 224
    run_resize_type = "center"
    run_mean = "0.485,0.456,0.406"
    run_std = "0.229,0.224,0.225"

    d3 = D3(dataset=dataset)
    dataset = d3.run(resize=run_resize, resize_type=run_resize_type, mean=run_mean, std=run_std)
    return dataset


def f5():
    """创建网络"""
    from algorithm_1 import Algorithm as A1

    run_num_class = 2

    a1 = A1()
    net = a1.run(num_class=run_num_class)
    logging.info(net)
    return net


def f6(net, dataset):
    """训练"""
    from train_1 import Train as T1

    run_epochs = 2

    t1 = T1(net=net, dataset=dataset)
    t1.run(epochs=run_epochs)
    return


def main():
    logging.info("start training")
    f1_dataset_path = f1()

    f2_train_set, f2_val_set = f2(f1_dataset_path)

    f3_dataset = f3(dataset=f2_train_set)

    f4_dataset = f3(dataset=f2_val_set)

    f5_net = f5()

    f6(f5_net, f3_dataset)


if __name__ == "__main__":
    main()
