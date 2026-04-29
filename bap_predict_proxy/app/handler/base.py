class TransferABC:
    def __init__(self, metadata):
        """
        meta: 模型元数据字典
        """
        self.metadata = metadata
        self.input_shape = None
        self.output_shape = None
        self.img_size = None
        self.channel_first = True
        self.find_size()

    def preprocess(self, path=None):
        """
        推理结果前置处理
        param:
            path: 待推理文件路径
        return:
            result: numpy.array类型
        """
        raise NotImplementedError("need implemented")

    def postprocess(self, output):
        """
        推理结果后置处理
        param:
                        output: 推理输出结果，numpy.array类型
        return:
                result: 各转换器自己定义
        """
        raise NotImplementedError("need implemented")

    def find_size(self):
        """从metadata里找到size"""
        shape = self.metadata["setting"]["input"][0]["dims"]
        if self.metadata["ai_framework_type"] == "pytorch":
            self.img_size = shape[-2:]
        elif self.metadata["ai_framework_type"] == "tensorflow":
            # 默认tensoflow2时 channel_last, channel放在后面
            if shape[-1] <= 3:
                self.img_size = shape[-3:-1]
                self.channel_first = False
            else:
                self.img_size = shape[-2:]
        else:
            raise RuntimeError("not support AI framework")