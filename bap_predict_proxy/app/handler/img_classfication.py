import torch
import time
import cv2
import numpy as np
import torch.nn.functional as F
from app.handler.base import TransferABC

from app.utils.common import parse, non_max_suppression


class Predictor(TransferABC):
    """Interface for constructing custom predictors."""

    def preprocess(self, data):
        """
        发起推理前的数据预处理
        Args:
            data: binary
        Return:
            inputs: tensor
        """
        shape = self.metadata["setting"]["input"][0]["dims"]
        if (shape[0] == -1) or (shape[0] == 1):
            inputs = np.zeros([1] + shape[1:])
        else:
            inputs = np.zeros([1] + shape)
        file_bytes = np.asarray(bytearray(data), dtype=np.uint8)
        if shape[1] == 1:
            img = cv2.imdecode(file_bytes, cv2.IMREAD_GRAYSCALE)  # 解码为灰度图像
            img = cv2.resize(img, self.img_size)  # 调整图像大小
            img = np.expand_dims(img, axis=0)  # 在第0维上增加一个维度
            img = np.ascontiguousarray(img)  # 使图像数据在内存中连续，以便在PyTorch中进行处理
        else:
            img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            img = cv2.resize(img, self.img_size)
            # channel_first需要转换
            if self.channel_first:
                img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, to 3x416x416
                img = np.ascontiguousarray(img)
        self.input_shape = inputs.shape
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
        pre_data = []
        conf_list = []
        for i in data:
            pre = i.split(":")
            conf_list.append(float(pre[0]))

        # softmax处理
        soft_conf = F.softmax(torch.from_numpy(np.asarray(conf_list))).numpy().tolist()

        for i, d in enumerate(soft_conf):
            tag = int(data[i].split(':')[1])
            pre_data.append(
                {"conf": float(d), "tag": self.metadata["labels"][tag]}
            )
            # pre_data.append(
            #     {"conf": float(d), "tag": self.metadata["labels"][i] if len(self.metadata["labels"]) >= i + 1 else i}
            # )
        return pre_data
