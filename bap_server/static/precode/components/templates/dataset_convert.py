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

from typing import Optional, Callable, Any, Tuple, List
from torchvision import transforms


class _StandardTransform(object):
    def __init__(self, transform: Optional[Callable] = None, target_transform: Optional[Callable] = None) -> None:
        self.transform = transform
        self.target_transform = target_transform

    def __call__(self, input: Any, target: Any) -> Tuple[Any, Any]:
        if self.transform is not None:
            input = self.transform(input)
        if self.target_transform is not None:
            target = self.target_transform(target)
        return input, target

    def _format_transform_repr(self, transform: Callable, head: str) -> List[str]:
        lines = transform.__repr__().splitlines()
        return ["{}{}".format(head, lines[0])] + ["{}{}".format(" " * len(head), line) for line in lines[1:]]

    def __repr__(self) -> str:
        body = [self.__class__.__name__]
        if self.transform is not None:
            body += self._format_transform_repr(self.transform, "Transform: ")
        if self.target_transform is not None:
            body += self._format_transform_repr(self.target_transform, "Target transform: ")

        return "\n".join(body)


class DatasetConvert:
    def __init__(self, dataset):
        """图片分类数据增强"""
        self.dataset = dataset

    def run(self, resize=244, resize_type="center", mean="0.485,0.456,0.406", std="0.229,0.224,0.225"):
        ts = [transforms.ToTensor()]
        # 裁剪方式默认中心裁剪, 否则随机裁剪
        if resize_type == "center":
            ts.append(transforms.CenterCrop(resize))
        else:
            ts.append(transforms.RandomResizedCrop(resize))

        # TODO 图形变换

        # 添加均值和方差
        mean = list(map(lambda x: float(x), mean.split(",")))
        std = list(map(lambda x: float(x), std.split(",")))
        ts.append(transforms.Normalize(mean=mean, std=std))

        t = transforms.Compose(ts)

        # 如果是dataset则直接替换transform， 否则取其中的dataset对象赋值
        if isinstance(self.dataset, Dataset):
            self.dataset.transform = t
            self.dataset.transforms = _StandardTransform(t)
        else:
            self.dataset.dataset.transform = t
            self.dataset.transforms = _StandardTransform(t)
        return self.dataset
