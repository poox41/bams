import tensorflow as tf

from dap_sdk.predict.model.base import ModelABC


class TFModel(ModelABC):
    framework_type = "tensorflow"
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
        return self.model.predict(input)
    
    def load(self):
        """
        加载模型
        model_path: 模型路径
        """
        self.model = tf.keras.models.load_model(self.model_path)