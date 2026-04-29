<center><h1>平台开发规范文档</h1></center>

[toc]

## 序. 文档简介

本文档提供了平台相关功能的开发规范，遵守此规范以便从而帮助开发者更好的使用本平台，提升开发效率。

## 1. 数据集

待补充

## 2. 模型开发

### 2.1 统一规范

#### 2.1.1 运行容器环境目录结构

平台采用容器调度的方式执行训练过程，关于训练时的代码、数据集、模型输出路径都有规范（以下均为绝对路径）：

| 路径                       | 流程      | 描述                                                         |
| -------------------------- | --------- | ------------------------------------------------------------ |
| /worksapce/code            | 训练+压缩 | 代码路径，也作为训练时的工作目录，填写启动时需要注意入口文件位置 |
| /worksapce/dataset         | 训练+压缩 | 数据集路径，包含训练时的选择的数据集下的所有文件和目录       |
| /workspace/result          | 训练+压缩 | 训练输出路径，在此路径下输出模型文件、精度结果文件等         |
| /workspace/pretrain-models | 训练+压缩 | 预训练模型，包含平台提供的预训练模型                         |
| /workspace/model           | 压缩      | 待压缩模型目录                                               |

#### 2.1.2 模型文件输出

如果需要使用平台提供的在线推理、离线sdk推理、等功能需要输出指定名称的模型文件：

- PyTorch

  目前平台支持两种格式的模型文件：

  1. pytorch格式

     输出模型文件名为`model.pt`。

  2. torchscript格式

     输出模型文件名为`model.pt`或者`model.torchscript.pt`。另：在导出torchscript格式时如果要进行在线推理等需要注意输入输出参数需要是张量格式。

- TensorFlow

  目前只支持导出`savedmodel`格式。

#### 2.1.3 模型精度输出

在上述`/workspace/result`输出固定文件名`result.json`，平台将会主动提取相关结果，提取规则和示例如下:

```json
{
		"accuracy": 0.08,  // 模型准确度
		"precision": 0.3 // 模型精确度
}
```

### 2.2 NoteBook开发规范

需要遵循模型开发统一规范进行目录管理

### 2.3 任务式训练规范

从项目根目录压缩所有代码文件为zip格式，创建任务式开发时上传该压缩包。

### 2.4 可视化训练规范

可视化训练组件的开发内容务必要包含两大部分: 组件主代码, 和参数说明Json,  参数说明json应在组件代码上方, 并以@doc_start开头和@doc结尾的字符串形式放在组件中, 例如:

```json
"""@doc_start
{
    "run_params" :[
        {
            "name": "dataset_import", // 参数名称
            "index": 1,								// 参数索引
            "type": "Dataset",				// 参数类型
            "help": "设置数据集路径",	 // 参数说明
            "field": "select",				// 输入参数类型 select(选择类型) | input(输入框类型)
            "default": {},	 	 				// 参数默认值
            "value": {},							// 参数输入值
            "required": true					// 参数是否必填(运行参数中的该字段为限制该字段是否必填)
        }
    ],
    "input_params": [],
    "output_params": [
        {
            "name": "dataset_out",		// 参数名称
            "index": 1,								// 参数索引
            "type": "Dataset",				// 参数(输出桩类型)类型
            "help": "数据集输出",			 // 参数说明
            "required": true					// 是否必连(输入输出中的该字段为限制当前连接点是否必连)
        }
    ]
}
@doc_end"""
```

参数中各个参数和值的说明:

参数类型说明

| 参数类型 | 描述                                                       |
| :------- | :--------------------------------------------------------- |
| Dataset  | 数据集， 参数的field是一个select，则需要调用数据集下拉接口 |
| Net      | 模型网络                                                   |
| Model    | 模型文件                                                   |
| String   | 字符串                                                     |
| Int      | 整型                                                       |
| Float    | 浮点                                                       |



下面针对各个组件主代码做规范详细说明和示例:

**1. 每个组件下必须包含run方法**

**2. 组件公有四种基础类型: 数据组件、算法组件、训练组件、验证组件**

- 其中数据导入、数据分割、数据转换都隶属于数据组件, 这三个过程也可以合并为一个数据组件



#### 数据导入组件规范

必须包含DatasetImport类 且该类下必须要有run方法, 建议返回数据集的path

示例:

```python
#!/usr/bin/env python
# -*- encoding: utf-8 -*-
"""@doc_start
{
    "run_params" :[
        {
            "name": "dataset_import",
            "index": 1,
            "type": "Dataset",
            "help": "设置数据集路径",
            "field": "select",
            "default": {},
            "value": {},
            "required": true
        }
    ],
    "input_params": [],
    "output_params": [
        {
            "name": "dataset_out",
            "index": 1,
            "type": "Dataset",
            "help": "数据集输出",
            "required": true
        }
    ]
}
@doc_end"""

import os


class DatasetImport:
    def __init__(self):
        """图片分类数据导入"""

    def run(self, dataset_path):
        """获取数据集
        @dataset: 数据集目录
        """
				...
        return dataset_path
```





#### 数据分割组件规范

必须包含DatasetCut类 且该类下必须要有run方法, 建议返回分割后的数据集路径集合

示例:

```python
#!/usr/bin/env python
# -*- encoding: utf-8 -*-

"""@doc_start
{
    "run_params": [
        {
            "name": "split_ratio",
            "index": 1,
            "help": "分割比例",
            "default": 0.8,
            "field": "input",
            "required": false
        }
    ],
    "input_params": [
        {
            "name": "dataset_import",
            "index": 1,
            "type": "Dataset",
            "help": "接收数据集",
            "required": true
        }
    ],
    "output_params": [
        {
            "name": "dataset_train",
            "index": 1,
            "type": "Dataset",
            "help": "训练数据集",
            "required": true
        },
        {
            "name": "dataset_validation",
            "index": 2,
            "type": "Dataset",
            "help": "验证数据集",
            "required": true
        }
    ]
}
@doc_end"""

import os
import logging
import torch
import torchvision
from torch.utils.data import dataset


class DatasetCut:
    def __init__(self, dataset_path):
        """图片分类数据拆分
        Args:
            dataset_dir ([type]): 数据集目录
        """
        self.dataset_path = dataset_path

    def run(self, split_ratio=0.8):
        """
        @dataset: 数据集目录
        """
				...
        return train_set, validate_set

```



#### 数据转换组件规范

必须包含DatasetConvert类 且该类下必须要有run方法, 返回转换后的数据

示例:

```python
#!/usr/bin/env python
# -*- encoding: utf-8 -*-

"""@doc_start
{
    "run_params": [
        {
            "name": "resize",
            "index": 1,
            "type": "Int",
            "help": "数据切割大小",
            "field": "input",
            "default": 224,
            "value": 224,
            "required": false
        },
        {
            "name": "resize_type",
            "index": 2,
            "type": "String",
            "help": "裁剪类型，默认是中心裁剪center，random为随机裁剪",
            "field": "input",
            "default": "center",
            "required": false
        },
        {
            "name": "mean",
            "index": 3,
            "type": "String",
            "help": "标准化均值",
            "field": "input",
            "default": "0.485,0.456,0.406",
            "required": false
        },
        {
            "name": "std",
            "index": 4,
            "type": "String",
            "help": "标准化方差",
            "field": "input",
            "default": "0.229,0.224,0.225",
            "required": false
        }

    ],
    "input_params": [
        {
            "name": "data_loader",
            "index": 1,
            "type": "Dataset",
            "help": "输入一个Pytorch的数据集对象",
            "required": true
        }
    ],
    "output_params": [
        {
            "name": "data_output",
            "index": 1,
            "type": "Dataset",
            "help": "输出一个Pytorch的数据集对象",
            "required": true
        }
    ]
}
@doc_end"""

class DatasetConvert:
    def __init__(self, dataset):
        """图片分类数据增强"""
        self.dataset = dataset

    def run(self, resize=244, resize_type="center", mean="0.485,0.456,0.406", std="0.229,0.224,0.225"):
				...
        return self.dataset

```



#### 算法组件规范

必须包含Algorithm类 且该类下必须要有run方法, 返回算法网络

示例:

```python
#!/usr/bin/env python
# -*- encoding: utf-8 -*-

"""@doc_start
{
    "run_params": [
        {
            "name": "class_num",
            "index": 1,
            "default": 2,
            "help": "分类数量",
            "required": false,
            "field": "input"
        }
    ],
    "input_params": [],
    "output_params": [
        {
            "name": "output_net",
            "index": 1,
            "type": "Net",
            "help": "算法模型网络输出",
            "required": true
        }
    ]
}
@doc_end"""

from torch import nn


class Algorithm(nn.Module):
    """
    定义模型网络结构
    """

    def __init__(self, vgg_name="VGG16"):
        super(Algorithm, self).__init__()

    def run(self, num_class=1000):
        """返回模型网络
        """
        ...
        return self
```



#### 训练组件规范

必须包含Train类 且该类下必须要有run方法, 需要将训练结果文件存放在/workspace/result/ 目录下

示例:

```python
#!/usr/bin/env python
# -*- encoding: utf-8 -*-

"""@doc_start
{
    "run_params": [
        {
            "name": "epochs",
            "type": "String",
            "default": 5,
            "value": "",
            "help": "训练轮数",
            "required": false,
            "field": "input"
        }
    ],
    "input_params": [
        {
            "name": "algorithm_net",
            "index": 1,
            "type": "Net",
            "help": "算法网络输入",
            "required": true
        },
        {
            "name": "dataset_train",
            "index": 2,
            "type": "Dataset",
            "help": "训练数据集",
            "required": true
        }
    ],
    "output_params": [
        {
            "name": "model_out",
            "type": "Model",
            "help": "训练模型输出",
            "required": true
        }
    ]
}
@doc_end"""

import logging
import torch
from torch import nn, optim


class Train:
    def __init__(self, net, dataset):
        """初始化训练对象方法

        Args:
            model (cls Model): 模型网络
            dataset (str): 训练数据集目录
        """
        self.net = net
        self.dataset = dataset

    def run(self, epochs):
        """执行训练"""
        ...
        ts = torch.jit.trace(self.net, torch.randn(1, 3, 244, 244).to(device), strict=False)
        ts.save("/workspace/result/model.pt")
        return self.net

```



#### 验证组件规范

必须包含Train类 且该类下必须要有run方法, 将验证结果文件存放在/workspace/result/ 目录下命名为result.json方可正常显示精确度和准确度

result.json示例

```json
{
		"accuracy": 0.08,  // 模型准确度
		"precision": 0.3 // 模型精确度
}
```

验证组件示例

```python
#!/usr/bin/env python
# -*- encoding: utf-8 -*-

"""@doc_start
{
    "run_params": [],
    "input_params": [
        {
            "name": "dataset_in",
            "index": 1,
            "type": "Dataset",
            "help": "验证数据集输入",
            "required": true
        },
        {
            "name": "model_in",
            "index": 2,
            "type": "Model",
            "help": "训练模型输入",
            "required": true
        }
    ],
    "output_params": []
}
@doc_end"""

import json
from torch import nn
import torch


class Validation:
    def __init__(self, dataset, model):
        """初始化训练对象方法
        Args:
            model (Model): 模型
            dataset (str): 训练数据集目录
        """
        self.model = model
        self.dataset = dataset

    def run(self):
        """执行验证"""
        sum_acc = 0
        ...
        result = {"accuracy": sum_acc / n}
        with open("/workspace/result/result.json", "w") as f:
            json.dump(result, f)
        return

```



## 3. 模型仓库

### 3.1 新增模型版本

#### 3.1.1 模型文件上传

平台支持训练任务里

**PyTorch**

| 模型文件格式 | 从训练导入                                                               | 本地上传        | 描述                                                                               |
| ------------ | ------------------------------------------------------------------------ | --------------- | ---------------------------------------------------------------------------------- |
| pt格式       | 在**训练结果路径**搜索`model.pt`文件                                     | 正常的pt格式    | 当前格式不支持模型服务和模型推理。                                                 |
| torchscript  | 在**训练结果路径**优先搜索`model.torchscript.pt`文件，然后搜索`model.pt` | torchscript格式 | 在导出torchscript模型需要注意模型forward方法的输出必须是一个tensor，才能支持推理。 |

**TensorFlow**:

| 模型文件格式   | 从训练导入                                           | 本地上传                                                                      |
| -------------- | ---------------------------------------------------- | ----------------------------------------------------------------------------- |
| savedmodel格式 | 在**训练结果路径**搜索`savedmodel`目录，不区分大小写 | zip包，解压后包含名为`savedmodel`目录，不区分大小写，目录下包括权重和参数文件 |

#### 3.1.2 标签文件上传

模型训练使用的所有数据集标签，按照训练顺序以换行符分隔。

#### 3.1.3 配置文件上传

下面是配置文件的示例

```
{
    "input": [
        {
            "name": "INPUT__0", 
            "data_type": "FP32",
            "dims": [1, 3, 224, 224]
        }
    ],
    "output": [
        {
            "name": "OUTPUT__0",
            "data_type": "FP32",
            "dims": [10]
        }
    ]
}
```

`input`代表模型的输入参数配置，`output`代表模型输出参数配置，支持多个输入或输出定义，并以`name`作为区别。

- `name`参数名，在线推理只支持单个参数，模型服务支持多参数，这里名称在一些模型导出时是可以指定参数名的。

  比如tensorflow的`savedmodel`,`input`参数名默认为：`input_1`;`output`参数名默认：`predictions`。

  注意：`pytorch`模型不需要制定参数名，只需要符合规则： `<name>__<index>`。

- `data_type`代表输入参数的张量类型，具体类型和长度的对应关系如下(FP代表浮点)：

  | 类型   | Size (bytes)       | TensorRT | TensorFlow | ONNX Runtime | PyTorch | API    | NumPy         |
  | ------ | ------------------ | -------- | ---------- | ------------ | ------- | ------ | ------------- |
  | BOOL   | 1                  | kBOOL    | DT_BOOL    | BOOL         | kBool   | BOOL   | bool          |
  | UINT8  | 1                  |          | DT_UINT8   | UINT8        | kByte   | UINT8  | uint8         |
  | UINT16 | 2                  |          | DT_UINT16  | UINT16       |         | UINT16 | uint16        |
  | UINT32 | 4                  |          | DT_UINT32  | UINT32       |         | UINT32 | uint32        |
  | UINT64 | 8                  |          | DT_UINT64  | UINT64       |         | UINT64 | uint64        |
  | INT8   | 1                  | kINT8    | DT_INT8    | INT8         | kChar   | INT8   | int8          |
  | INT16  | 2                  |          | DT_INT16   | INT16        | kShort  | INT16  | int16         |
  | INT32  | 4                  | kINT32   | DT_INT32   | INT32        | kInt    | INT32  | int32         |
  | INT64  | 8                  |          | DT_INT64   | INT64        | kLong   | INT64  | int64         |
  | FP16   | 2                  | kHALF    | DT_HALF    | FLOAT16      |         | FP16   | float16       |
  | FP32   | 4                  | kFLOAT   | DT_FLOAT   | FLOAT        | kFloat  | FP32   | float32       |
  | FP64   | 8                  |          | DT_DOUBLE  | DOUBLE       | kDouble | FP64   | float64       |
  | BYTES  | Variable (max 232) |          | DT_STRING  | STRING       |         | BYTES  | dtype(object) |

- `dims`作为模型输入的张量形状，必须和模型实际输入和输出匹配，

  示例中：`"[1, 3, 224, 224]` 
  
  - 1代表输入的样本个数，如果支持批量推理填写`-1`
  - [3,224,224] 代表样本是一个3纬张量，正是一张3通道的图片
  
  下面有部分示例：
  
  | 模型网络           | 输入dims      | 输出dims     |
  | ------------------ | ------------- | ------------ |
  | VGG（图像分类）    | [1,3,224,224] | [1000]       |
  | YoloV5（图像检测） | [1,3,640,640] | [1,25200,16] |

### 3.2 模型压缩

模型压缩模块是通过内置压缩算法对模型进行压缩的功能，平台内置yolov5的算法模板进行压缩，分为交互模式以及编辑模式两种方式,可以对模型进行蒸馏，剪枝（稀疏化，剪枝，微调），量化的压缩操作

压缩过程：蒸馏 => 剪枝(稀疏化=> 剪枝=> 微调) => 量化,
1. 源模型可直接进行蒸馏，剪枝，或者量化
2. 相同操作不可多次进行，如蒸馏后不可再次蒸馏
3. 不可逆，指蒸馏后可剪枝或量化，剪枝后就不可再蒸馏，量化后也不可剪枝和蒸馏
4. 剪枝需要完整的执行稀疏化，剪枝，微调三步操作，按序执行，不可跳过，不可逆
5. 蒸馏中的教师模型可从模型仓库选择由yolov5(m,l).pt训练出来的模型

**交互模式**：提供封装好的代码脚本，只需要填写一些关键的参数即可对模型进行压缩

**编辑模式**：将模板代码拷贝到工作台，开发者可在工作台中调试代码进行模型压缩，代码在/workspace/code下按照蒸馏，剪枝，量化隔离

- 蒸馏：脚本`python3 /workspace/code/distilling/train.py --data 数据集 --weights 学生模型 
--cfg 学生模型配置文件 --distill --epochs 100 --batch-size 8 --temperature 温度 --t_weights 教师模型`
- 剪枝：
  1. 稀疏化脚本`python3 /workspace/code/pruning/train_sparsity.py --st --sr 稀疏度 --data 数据集
  --weight 模型文件 --cfg 模型配置文件 --adam --epochs 100 ` 
  2. 剪枝脚本`python3 /workspace/code/pruning/prune.py --weights 模型文件 --percent 剪枝百分比 --data 数据集 --cfg 
  模型配置文件 --batch-size 8` 
  3. 微调脚本`python3 /workspace/code/pruning/finetune_pruned.py --weights 模型文件 --adam --epochs 100 --data 数据集 
  --batch-size 1`
- 量化：`python3 /workspace/code/quantization/dap_compress_slim.py --in_weights 模型文件`
- 导出torch script模型，`python3 /workspace/code/{剪枝，蒸馏，量化}/models/export.py --weights 模型文件 --save_dir 保存路径`

下面是模型压缩支持的模型要求：

| 模型类型 | 模型文件类型          | 模型配置文件                            |
|------|-----------------|-----------------------------------|
| 文本检测 | pytorch         | 根据源模型的预训练模型选择yolov5(s,x,m,l).yaml |
| 图像检测 | pytorch         | 根据源模型的预训练模型选择yolov5(s,x,m,l).yaml |


### 3.3 模型在线推理

在线模型推理是一种通过上传待推理文件并配置推理服务资源来实现推理过程的功能，平台内置了一些统一的转换器，负责处理模型推理所需要的数据前置或推理结果解析，从而简化用户推理操作。

下面是在线模型推理支持的模型要求：

| 模型类型 | 模型输入要求                   | 模型输出要求                                  |
| -------- | ------------------------------ | --------------------------------------------- |
| 图像分类 | 符合配置文件定义的张量形状数据 | 按标签顺序输出置信度，转换器统一做softmax处理 |
| 图像检测 | 符合配置文件定义的张量形状数据 | [(x1, y1, x2, y2, conf, cls)]格式数据         |

### 3.4 模型离线推理

#### 3.4.1 sdk依赖环境

python环境：`python >= 3.7`

#### 3.4.2 sdk安装

下载了sdk后解压进入到项目根目录下执行下面的命令

`python3 setup.py install `

#### 3.4.3 sdk使用

安装好sdk之后首先需要从平台下载模型以及模型元数据文件，多个模型按下面目录结构存放

```
models  
└── yolov5    # 模型名
    ├── model.pt  # 模型文件, pytorch是torchscript类型，必须是model.pt
    └── model.json  # 模型元数据
```

引用sdk进行推理，提供两种方式

1. python第三方模块导入，示例如下

```python
from dap_sdk.predict import OfflinePredict
from dap_sdk.predict.transfer import YoloV5Transfer

from dap_sdk.predict import OfflinePredict
from dap_sdk.predict.transfer import YoloV5Transfer, IMGCFTransfer

models_path = "/Users/tankaihua/Desktop/配置/models"  # 指定平台导出模型文件路径
predict_tool = OfflinePredict(models_path=models_path) # 声明离线推理对象
metadata = predict_tool["yolov5"].metadata # 模型元数据，需要制定模型名
ts = YoloV5Transfer(metadata=metadata) # yolov5构建转换器
input = ts.preprocess(path="/Users/tankaihua/Desktop/图片/动物/001.jpg") # 转换器前置处理数据
output = predict_tool["yolov5"].infer(input) # 执行推理
result = ts.postprocess(output) # 转换器后置处理
print(result)
```

2. 命令行工具使用

```shell
dapctl predict model vgg --input=./test.jpg  --models=/models --ts=imgcf
# 参数解释
# args[0] [e. predict]: 动作
# args[1] [e. model]: 资源类型
# args[2] [e. yolov5]: 资源名称
# --input: 输入图片路径
# --models: 模型存放路径 默认：/models
# --ts: 使用的转换器 选择：yolov5（yolov5检测使用），imgcf(图像分类)
```

## 4. 模型服务

模型服务模块根据模型仓库提供的模型及其元数据文件来实现平台对外提供的api能力，下面是模型服务相关的接口定义。

### 4.1 模型服务API

#### 获取模型详情

**URL**: GET  `/v2/models/models/versions/1`

**响应**：

```json
{
    "name": "test",
    "versions": [
        "1"
    ],
    "platform": "pytorch_libtorch", 
    "inputs": [
        {
            "name": "INPUT__0",
            "datatype": "FP32",
            "shape": [1, 3, 224, 224]
        }
    ],
    "outputs": [
        {
            "name": "OUTPUT__0",
            "datatype": "FP32",
            "shape": [4519]
        }
    ]
}
```

#### 发起模型推理

**URL**: POST`/v2/models/test/versions/1/infer`

**请求体**：

```json
{
    "id": "1",
    "inputs": [
        {
            "name": "INPUT__0",
            "datatype": "FP32",
            "shape": [1, 3, 224, 224], # data的shape
            "data": [xxx] # 图片内容转换成张量再转换成数组例如 a.numpy().tolist()
        }
    ],
    "outputs": [ # 扩展内容 参考
        {
            "name": "OUTPUT__0",
            "parameters": {
                "classification": n  # 图像分类支持该参数， 返回TOP N的预测标签个数
            }
        }
    ]

```

**响应**：

```json
{
    "id": "1",
    "model_name": "test",
    "model_version": "1",
    "outputs": [
        {
            "name": "OUTPUT__0",
            "datatype": "BYTES",
            "shape": [2],
            "data": ["11587.829102:0","-11826.686523:1"] # data为模型的输出，不同网络的结果可能不一样，是一个tensor
        }
    ]
}
```

#### 推理示例

```python
		import requests
    import cv2
    import numpy as np


    def triton_to_np_dtype(dtype):
        if dtype == "BOOL":
            return bool
        elif dtype == "INT8":
            return np.int8
        elif dtype == "INT16":
            return np.int16
        elif dtype == "INT32":
            return np.int32
        elif dtype == "INT64":
            return np.int64
        elif dtype == "UINT8":
            return np.uint8
        elif dtype == "UINT16":
            return np.uint16
        elif dtype == "UINT32":
            return np.uint32
        elif dtype == "UINT64":
            return np.uint64
        elif dtype == "FP16":
            return np.float16
        elif dtype == "FP32":
            return np.float32
        elif dtype == "FP64":
            return np.float64
        elif dtype == "BYTES":
            return np.object_
        return None


    def parse(output):
        datatype = output["datatype"]
        np_array = np.array(output["data"], dtype=triton_to_np_dtype(datatype))
        np_array = np_array.reshape(output["shape"])
        return np_array


    def softmax(x):
        f_x = np.exp(x) / np.sum(np.exp(x))
        return f_x


    img = cv2.imread("xxx/a.jpg", cv2.IMREAD_COLOR)
    img = cv2.resize(img, (224, 224))
    img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, to 3x416x416
    inputs = np.zeros([1, 3, 224, 224])
    inputs[0, :, :, :] = img

    host = "{{host}}"

    data = {
        "id": "1",
        "inputs": [
            {
                "name": "INPUT__0",
                "datatype": "FP32",  # 类型
                "shape": [1, 3, 224, 224],  # 张量形状，这里代表是一张3通道 width 224 heigh 224的 图片
                "data": inputs.tolist(),  # 图片内容转换成张量再转换成数组例如 a.numpy().tolist()
            }
        ],
        "outputs": [{"name": "OUTPUT__0"}],  # 分类检测支持该参数， 返回TOP N的预测标签个数
    }

    headers = {"Content-Type": "application/json"}

    res = requests.post("{}/v2/models/models/versions/1/infer".format(host), headers=headers, json=data)
    print(res.text)
    a = parse(res.json()["outputs"][0])
    print(softmax(a))
```



