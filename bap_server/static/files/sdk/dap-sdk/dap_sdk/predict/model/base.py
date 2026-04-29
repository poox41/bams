class ModelABC:
    def __init__(self, model_path, metadata):
        """
        path: 模型文件所在路径
        """
        self.model_path = model_path
        self.metadata = metadata
				
    def infer(self, input):
        """
        执行模型推理
        param:
            input: numpy.array类型
            return:
                    result: numpy.array类型
        """
        raise NotImplementedError("need implemented")
