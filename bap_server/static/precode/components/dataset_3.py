#!/usr/bin/env python
# -*- encoding: utf-8 -*-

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

    def run(self, resize=224, resize_type="center", mean="0.485,0.456,0.406", std="0.229,0.224,0.225"):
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
        if isinstance(self.dataset, DatasetConvert):
            self.dataset.transform = t
            self.dataset.transforms = _StandardTransform(t)
        else:
            self.dataset.dataset.transform = t
            self.dataset.transforms = _StandardTransform(t)
        return self.dataset
