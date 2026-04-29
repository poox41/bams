import logging
import json
import click
import os

logger = logging.getLogger(__name__)
os.environ['TF_CPP_MIN_LOG_LEVEL'] ='2'

@click.group()
def predictcli():
 pass

@predictcli.command('predict')
@click.option('--debug', default=False, help="debug模式")
@click.option('--ts', default=None, help="转换器")
@click.option('--input', type=click.Path(exists=True), help="推理输入")
@click.option('--models', type=click.Path(exists=True), help="模型路径")
@click.argument('resource', required=True)
@click.argument('name', required=True)
def predict(resource, name, input, models, ts, debug):
    logging.getLogger().setLevel(logging.DEBUG if debug else logging.ERROR)
    if resource == "model":
        predict_model(name, input, models, ts)
    else:
        raise NotImplementedError("not support resource")



def predict_model(name, input, models, ts_name=None):
    """推理模型"""
    from dap_sdk.predict import OfflinePredict
    from dap_sdk.predict.transfer import YoloV5Transfer, IMGCFTransfer
    models_path = models  # 指定平台导出模型文件路径
    predict_tool = OfflinePredict(models_path=models_path) # 声明离线推理对象
    metadata = predict_tool[name].metadata # 模型元数据
    if ts_name == "imgcf":
        ts = IMGCFTransfer(metadata=metadata) # 构建转换器
    elif ts_name == "yolov5":
        ts = YoloV5Transfer(metadata=metadata)
    else:
        raise NotImplementedError("not support transfer")
    input = ts.preprocess(path=input) # 转换器前置处理数据
    output = predict_tool[name].infer(input) # 执行推理
    result = ts.postprocess(output) # 转换器后置处理
    print(json.dumps(result, sort_keys=True, indent=4, separators=(",", ":")))


def main():
    cli = click.CommandCollection(sources=[predictcli])
    cli()


if __name__ == "__main__":
    main()