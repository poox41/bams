#!/usr/bin/env python
# -*- encoding: utf-8 -*-

import json
from torch import nn, optim
import torch
import logging


class Train:
    def __init__(self, net, dataset):
        """初始化训练对象方法

        Args:
            model (cls Model): 模型网络
            dataset (str): 训练数据集目录
        """
        self.net = net
        self.dataset = dataset

    def _get_data_loader(self):
        """获取数据"""
        return torch.utils.data.DataLoader(self.dataset)
        # return [(torch.randn(1, 3, 244, 244), torch.empty(1, dtype=torch.long).random_(5))]

    def run(self, epochs):
        """执行训练"""
        optimizer = optim.Adam(self.net.parameters(), lr=0.01, weight_decay=0.001)
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.net.to(device)
        lossFN = nn.CrossEntropyLoss().to(device)
        acc = 0
        for epoch in range(1, epochs + 1):
            sum_loss = 0
            sum_acc = 0
            n = 0
            for (input, target) in self._get_data_loader():
                target = target.to(device)
                target_pred = self.net(input.to(device))  # 预测结果

                loss = lossFN(target_pred, target)

                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

                sum_loss += loss.item()
                sum_acc += (target_pred.argmax(dim=1) == target).sum().item()
                n += target.shape[0]
            acc = sum_acc / n
            logging.info("epoch %d: loss=%.4f \t acc=%.4f \t" % (epoch, sum_loss / n, acc))
        else:
            result = {"accuracy": acc}
            with open("/workspace/result/result.json", "w") as f:
                json.dump(result, f)

        # torch.save(self.net.state_dict(), "./model.pt")
        ts = torch.jit.trace(self.net, torch.randn(1, 3, 244, 244).to(device), strict=False)
        ts.save("/workspace/result/model.pt")
        return
