import torch
import logging
import cv2
import numpy as np
import torch.nn.functional as F

from .base import TransferABC

class IMGCFTransfer(TransferABC):
    """Interface for constructing custom predictors."""

    def preprocess(self, path):
        """
        发起推理前的数据预处理
        Args:
            path: 图片路径
        Return:
            inputs: numpy array
        """
        inputs = np.zeros(self.shape)
        img = cv2.imread(path)
        img = cv2.resize(img, self.img_size)
        # channel_first需要转换
        if self.channel_first:
            img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, to 3x416x416
            img = np.ascontiguousarray(img)
        inputs[0, :, :, :] = img
        return inputs

    def postprocess(self, data):
        """
        推理后的数据转化
        Args:
            data: numpy array
        Return:
            output: [(conf, tag)]
        """
        logging.debug(data.shape, data)
        pre_data = []
        if len(data.shape) == 2:
            data = data[0]
        # softmax处理
        soft_conf = F.softmax(torch.from_numpy(np.asarray(data)), dim=0).numpy().tolist()
        logging.debug(soft_conf)
        for i, d in enumerate(soft_conf):
            pre_data.append({"conf": float(d), "tag": self.metadata["labels"][i] if len(self.metadata["labels"]) < i+1 else i})
        return pre_data