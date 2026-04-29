#!/usr/bin/env python
# -*- encoding: utf-8 -*-

"""@doc_start
{
    "run_params": [],
    "input_params": [
        {
            "name": "dataset_in",
            "index": 1,
            "type": "Dataset",
            "help": "验证数据集输入",
            "required": true
        },
        {
            "name": "model_in",
            "index": 2,
            "type": "Model",
            "help": "训练模型输入",
            "required": true
        }
    ],
    "output_params": []
}
@doc_end"""

import json
from torch import nn
import torch


class Validation:
    def __init__(self, dataset, model):
        """初始化训练对象方法
        Args:
            model (Model): 模型
            dataset (str): 训练数据集目录
        """
        self.model = model
        self.dataset = dataset

    def _get_data_loader(self):
        """获取数据"""
        return torch.utils.data.DataLoader(self.dataset)
        # return [(torch.randn(1, 3, 244, 244), torch.empty(1, dtype=torch.long).random_(5))]

    def run(self):
        """执行验证"""
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        lossFN = nn.CrossEntropyLoss().to(device)
        sum_loss = 0
        sum_acc = 0
        n = 0
        for (input, target) in self._get_data_loader():
            target = target.to(device)
            target_pred = self.model(input.to(device))  # 预测结果
            print(target_pred, target)
            loss = lossFN(target_pred, target)
            sum_loss += loss.item()
            sum_acc += (target_pred.argmax(dim=1) == target).sum().item()
            n += target.shape[0]
        print("loss=%.4f \t acc=%.4f \t" % (sum_loss / n, sum_acc / n))
        result = {"accuracy": sum_acc / n}
        with open("/workspace/result/result.json", "w") as f:
            json.dump(result, f)
        return
