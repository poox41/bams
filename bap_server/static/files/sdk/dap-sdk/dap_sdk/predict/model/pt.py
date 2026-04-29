import logging
import torch
import time

from dap_sdk.predict.model.base import ModelABC


class PTModel(ModelABC):
    framework_type = "pytorch"

    def __init__(self, model_path, metadata):
        """
        path: 模型文件所在路径
        """
        super().__init__(model_path, metadata)
        self.model = None
        self.load()

    def infer(self, input):
        """
        执行模型推理
        param:
        input: numpy.array类型
        return:
                result: numpy.array类型
        """
        input = torch.from_numpy(input).float()
        logging.debug(f"start infer: {time.time()}")
        tensors = self.model(input)
        logging.debug(f"end infer: {time.time()}")
        return tensors.detach().numpy()

    def load(self):
        """
        加载模型
        model_path: 模型路径
        """
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = torch.jit.load(self.model_path, map_location=device)
