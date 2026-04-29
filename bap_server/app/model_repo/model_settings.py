"""
Net来源：https://ai.baidu.com/bml/app/adapt/edge，
从接口里获取数据后解析
示例代码：提取支持英伟达GPU的网络
pytorch_all_net = []
for i in json.loads(a)["result"]["items"]:
    if i["framework"] == "tensorflow" and i["soc"] == "x86-nvidia-gpu" and i["platform"] == "linux":
        pytorch_all_net.append(i["network"])
"""

import json
import logging

from app.utils import file_storage
from app.utils.enums import EnumType
from flask_babel import lazy_gettext as gettext
from app.utils.api_exception import BadRequestException, NotFoundException

LOG = logging.getLogger(__name__)


PyTorch__IMG_Classification__Net = [
    "AlexNet",
    "DPN107",
    "DPN131",
    "DPN68",
    "DPN92",
    "DPN98",
    "DenseNet121",
    "DenseNet161",
    "DenseNet169",
    "DenseNet201",
    "EfficientNetB0",
    "EfficientNetB1",
    "EfficientNetB2",
    "EfficientNetB3",
    "EfficientNetB4",
    "EfficientNetB5",
    "EfficientNetB6",
    "EfficientNetB7",
    "HRNet_W18_C",
    "HRNet_W30_C",
    "HRNet_W32_C",
    "HRNet_W40_C",
    "HRNet_W44_C",
    "HRNet_W48_C",
    "Inception-ResNet-V2",
    "InceptionV1",
    "InceptionV2",
    "InceptionV3",
    "InceptionV4",
    "MobileNetV1",
    "MobileNetV2",
    "MobileNetV3_large",
    "MobileNetV3_large_075",
    "MobileNetV3_small",
    "MobileNetV3_small_075",
    "ResNeXt101",
    "ResNeXt50",
    "ResNet101-V1",
    "ResNet101_vd",
    "ResNet152",
    "ResNet152_vd",
    "ResNet18",
    "ResNet18_vd",
    "ResNet34",
    "ResNet34_vd",
    "ResNet50-V1",
    "ResNet50_vd",
    "SE-ResNeXt101",
    "SE-ResNeXt50",
    "SE-ResNet101",
    "SE-ResNet152",
    "SE-ResNet18",
    "SE-ResNet34",
    "SE-ResNet50",
    "SENet154",
    "SqueezeNetV1.0",
    "SqueezeNetV1.1",
    "VGG11",
    "VGG13",
    "VGG16",
    "VGG19",
]

TensorFlow__IMG_Classification__Net = [
    "AlexNet",
    "DenseNet121",
    "DenseNet161",
    "DenseNet169",
    "DenseNet201",
    "Inception-ResNet-V2",
    "InceptionV1",
    "InceptionV2",
    "InceptionV3",
    "InceptionV4",
    "MobileNetV1",
    "MobileNetV2",
    "MobileNetV3_large",
    "MobileNetV3_large_075",
    "MobileNetV3_small",
    "MobileNetV3_small_075",
    "ResNeXt101",
    "ResNeXt50",
    "ResNet101-V1",
    "ResNet101-V2",
    "ResNet152",
    "ResNet18",
    "ResNet34",
    "ResNet50-V1",
    "ResNet50-V2",
    "SE-ResNeXt101",
    "SE-ResNeXt50",
    "SE-ResNet101",
    "SE-ResNet152",
    "SE-ResNet18",
    "SE-ResNet50",
    "SENet154",
    "SqueezeNetV1.0",
    "SqueezeNetV1.1",
    "SqueezeResNetV1.0",
    "SqueezeResNetV1.1",
    "VGG11",
    "VGG13",
    "VGG16",
    "VGG19",
]

IMG_Detect__Net = ["MobileNetV1-SSD", "VGG16-SSD", "VGG16-SSD512", "YoloV5", "YoloV3"]


PredictConfig = """
platform: "{platform}"
max_batch_size: {max_batch_size}
input [
    {input_data}
]
output [
    {output_data}
]
"""
PredictConfigInputParam = """{
        name: "{{name}}"
        data_type: TYPE_{{data_type}}
        dims: {{dims}}
    }"""

PredictConfigOutputParam = """{
        name: "{{name}}"
        data_type: TYPE_{{data_type}}
        dims: {{dims}}
        label_filename: "labels.txt"
    }"""


class TensorDataType(EnumType):
    BOOL = ("BOOL", 1)
    UINT8 = ("UINT8", 1)
    UINT16 = ("UINT16", 2)
    UINT32 = ("UINT32", 4)
    UINT64 = ("UINT64", 8)
    INT16 = ("INT16", 2)
    INT32 = ("INT32", 4)
    INT64 = ("INT64", 8)
    FP16 = ("FP16", 2)
    FP32 = ("FP32", 4)
    FP64 = ("FP64", 8)
    BYTES = ("BYTES", "Variable (max 232)")


def check_model_setting(setting_path):
    """检查模型配置文件"""
    # 获取配置文件
    with file_storage.read(setting_path, "r") as f:
        try:
            data = json.load(f)
        except Exception as e:
            LOG.error("parse setting file failed {}".format(str(e)))
            raise BadRequestException(gettext("parse setting file failed"))
    # 检查输入配置
    check_input_setting(data["input"])

    # 检查输出配置
    check_input_setting(data["output"])
    return data


def check_input_setting(inputs):
    """检查输入输出参数"""
    for input in inputs:
        if not input or not all([input.get("name"), input.get("data_type"), input.get("dims")]):
            raise BadRequestException(gettext("setting file format error"))

        if input.get("data_type") not in TensorDataType._values:
            raise BadRequestException(
                gettext("setting file 'data_type' not found type {}").format(input.get("data_type"))
            )

        if not isinstance(input.get("dims"), list):
            raise BadRequestException(gettext("setting file 'dims' must be arrary"))
    return input
