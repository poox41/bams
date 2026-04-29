import logging
import os
import json

from dap_sdk.predict.model import PTModel, TFModel


class OfflinePredict:
    def __init__(self, models_path):
        """
        初始化模型路径，并检查格式
        param:
                model_path: 模型所在路径
        """
        self.model_setting = {}
        self.model = None
        self.check_models_path(models_path)

    def check_models_path(self, models_path):
        """检查模型路径是否合法"""
        if not models_path:
            raise ValueError("models_path can not be null")
        if not os.path.exists(models_path):
            raise FileNotFoundError("models_path not found")
        for i in os.listdir(models_path):
            _check_path = os.path.join(models_path, i)
            model_file_path = ""
            model_json_path = os.path.join(_check_path, "model.json")
            model_json_data = ""
            if os.path.isdir(_check_path):
                # 获取json文件
                if not os.path.exists(model_json_path):
                    raise FileNotFoundError(f"{_check_path} not found model.json file")
                # 加载json
                with open(model_json_path, "r") as f:
                    model_json_data = json.load(f)
                logging.debug(model_json_data)
                self._load_model_json(_check_path, model_json_data)
                self._load_model_weight(_check_path)

    def _load_model_json(self, check_path, model_json_data):
        """加载模型json文件的格式"""
        require_key = ["model_name", "ai_framework_type", "labels", "setting"]
        for i in require_key:
            if model_json_data.get("require_key"):
                raise KeyError(f"model path {check_path} json key {i} not found" % (check_path, i))
        model_name = os.path.basename(check_path)
        self.model_setting.setdefault(model_name, {})["metadata"] = model_json_data
        return

    def _load_model_weight(self, check_path):
        """加载模型权重文件的格式"""
        model_name = os.path.basename(check_path)
        if self.model_setting[model_name]["metadata"]["ai_framework_type"] == "pytorch":
            weight_path = os.path.join(check_path, "model.pt")
        elif self.model_setting[model_name]["metadata"]["ai_framework_type"] == "tensorflow":
            weight_path = os.path.join(check_path, "savedmodel")
        if not os.path.exists(weight_path):
            raise FileNotFoundError(f"{check_path} not found {weight_path} file")

        self.model_setting.setdefault(model_name, {})["weight_path"] = weight_path
        return

    def __getitem__(self, key):
        """
        通过模型名称返回对应的模型推理子类
        param:
                model_path: 模型所在路径
        """
        if key not in self.model_setting:
            raise KeyError(f"model not found {key}")
        else:
            if self.model_setting[key].get("model"):
                return self.model_setting[key]["model"]
            else:
                if self.model_setting[key]["metadata"]["ai_framework_type"] == "pytorch":
                    _model = PTModel(self.model_setting[key]["weight_path"], self.model_setting[key]["metadata"])
                elif self.model_setting[key]["metadata"]["ai_framework_type"] == "tensorflow":
                    _model = TFModel(self.model_setting[key]["weight_path"], self.model_setting[key]["metadata"])
                else:
                    raise RuntimeError("not support AI framework")
                self.model_setting[key]["model"] = _model
            return self.model_setting[key]["model"]
