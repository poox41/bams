import torch
import time
import cv2
import numpy as np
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
        # yolov5 preprocessing
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        img = cv2.resize(img, (640, 640))
        img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, to 3x416x416
        img = np.ascontiguousarray(img)
        input = torch.from_numpy(img)
        input = input.float()
        input /= 255.0  # 0 - 255 to 0.0 - 1.0
        inputs[0, :, :, :] = input
        self.input_shape = inputs.shape
        return inputs.tolist()

    def postprocess(self, data):
        """
        推理后的数据转化
        Args:
            data: numpy array
        Return:
            output: [(x1, y1, x2, y2, conf, cls)]
        """
        postprocess_output = torch.from_numpy(data)
        pred = non_max_suppression(postprocess_output, conf_thres=0.01)
        res = []
        for p in pred:
            tmp = p.tolist()
            if tmp:
                res.extend(tmp)
        return res
