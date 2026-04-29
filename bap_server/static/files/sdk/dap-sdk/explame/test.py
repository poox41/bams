from dap_sdk.predict import OfflinePredict
from dap_sdk.predict.transfer import YoloV5Transfer, IMGCFTransfer

models_path = "./models"  # 指定平台导出模型文件路径
predict_tool = OfflinePredict(models_path=models_path) # 声明离线推理对象
metadata = predict_tool["vgg-pt"].metadata # 模型元数据
ts = IMGCFTransfer(metadata=metadata) # 构建转换器
input = ts.preprocess(path="/Users/a/Desktop/dap-work/dap测试/yolov5/dataset/coco128/images/train/000000000025.jpg") # 转换器前置处理数据
output = predict_tool["vgg-pt"].infer(input) # 执行推理
result = ts.postprocess(output) # 转换器后置处理
print(result)