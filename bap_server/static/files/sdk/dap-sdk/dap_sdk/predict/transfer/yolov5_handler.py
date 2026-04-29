import logging
import torch
import cv2
import numpy as np

from .base import TransferABC
from .utils import non_max_suppression

class YoloV5Transfer(TransferABC):
    """Interface for constructing custom predictors."""

    def __init__(self, metadata):
        super().__init__(metadata)
        self.width, self.height = metadata["setting"]["input"][0]["dims"][-2], metadata["setting"]["input"][0]["dims"][-1]

    def preprocess(self, path):
        """
        发起推理前的数据预处理
        Args:
            path: 图片路径
        Return:
            inputs: tensor
        """
        inputs = torch.zeros(1, 3, self.width, self.height)
        # yolov5 preprocessing
        img = cv2.imread(path)
        img = cv2.resize(img, (640, 640))
        img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, to 3x416x416
        img = np.ascontiguousarray(img)
        input = torch.from_numpy(img)
        input = input.float()
        input /= 255.0  # 0 - 255 to 0.0 - 1.0
        inputs[0, :, :, :] = input
        return inputs.numpy()

    def postprocess(self, data):
        """
        推理后的数据转化
        Args:
            data: numpy array
        Return:
            output: [(x1, y1, x2, y2, conf, cls)]
        """
        logging.debug(data)
        postprocess_output = torch.from_numpy(data)
        pred = non_max_suppression(postprocess_output, conf_thres=0.0001)
        res = []
        for p in pred:
            tmp = p.tolist()
            if tmp:
                res.append(tmp[0])
        logging.debug(res)
        return res
