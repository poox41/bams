#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: mingbo.xing
@contact: mingbo.xing@daocloud.io
@time: 2022/3/9 3:13 下午
"""
import os.path
import logging
import cv2
import numpy as np
from subprocess import Popen
import os

LOG = logging.getLogger(__name__)


def adjust_vibrance_rgb(channel, c_max, amt):
    """
    调整自然饱和度rgb通道参数
    :param channel: 通道
    :param c_max: 像素中rgb通道的最大值
    :param amt: 通道调整参数
    :return: 调整后的通道
    """
    # channel+(c_max-channel)*amt
    new_channel = np.add(channel, np.multiply(np.subtract(c_max, channel), amt))
    # 格式化数据
    new_channel = np.clip(new_channel, 0, 255).astype(np.uint8)

    return new_channel


def adjust_contrast_rgb(channel, adjust):
    # b /= 255
    channel = np.divide(channel, np.full_like(a=channel, fill_value=255))
    # b -= 0.5
    channel = np.subtract(channel, np.full_like(a=channel, fill_value=0.5))
    # b *= adjust
    channel = np.multiply(channel, np.full_like(a=channel, fill_value=adjust))
    # b += 0.5
    channel = np.add(channel, np.full_like(a=channel, fill_value=0.5))
    # b *= 255
    channel = np.multiply(channel, np.full_like(a=channel, fill_value=255))
    # 格式化数据
    channel = np.clip(channel, 0, 255).astype(np.uint8)

    return channel


def adjust_hue(image, hue: int):
    """
    调整色调
    """
    img = image[:, :, [0, 1, 2]]
    # RGB 转 HSV通道
    img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(img_hsv)
    # 对H 色调进行调整
    h_img = np.add(h, np.full_like(a=h, fill_value=abs(hue / 4)))
    # 限制色彩边界&转换数据类型为uint8
    h_img = np.clip(h_img, 0, 255).astype(np.uint8)
    # 合并通道
    img_merge = cv2.merge([h_img, s, v])
    # HSC 转 RGB
    img_rgb = cv2.cvtColor(img_merge, cv2.COLOR_HSV2BGR)
    return img_rgb


def adjust_contrast(image, contrast: int):
    """
    调整对比度
    """
    b, g, r = cv2.split(image)
    adjust = ((contrast + 100) * 0.01) ** 2
    contras_img = cv2.merge(
        [adjust_contrast_rgb(b, adjust), adjust_contrast_rgb(g, adjust), adjust_contrast_rgb(r, adjust),]
    )
    return contras_img


def adjust_brightness(image, brightness: int):
    """
    调整亮度
    """
    image = image.astype(np.float32) / 255.0
    img_hls = cv2.cvtColor(image, cv2.COLOR_BGR2HLS)
    # 1.调整亮度（线性变换)
    img_hls[:, :, 1] = (1 + brightness / float(100)) * img_hls[:, :, 1]
    img_hls[:, :, 1][img_hls[:, :, 1] > 1] = 1
    img_bgr = cv2.cvtColor(img_hls, cv2.COLOR_HLS2BGR) * 255
    img_bgr = img_bgr.astype(np.uint8)

    return img_bgr


def adjust_saturation(image, saturation: int):
    """
    调整饱和度
    """
    adjust = (saturation + 100) * 0.01
    img_hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    img_hsv[:, :, 1] = adjust * img_hsv[:, :, 1]
    # # 划分h，s，v 通道
    # h, s, v = cv2.split(img_hsv)
    # # 调整s 通道
    # s_img = np.multiply(s, np.full_like(a=s, fill_value=adjust))
    # # 限制色彩边界&转换数据类型为uint8
    # s_img = np.clip(s_img, 0, 255).astype(np.uint8)
    # # 合并色彩通道
    # img_merge = cv2.merge([h, s_img, v])
    img_rgb = cv2.cvtColor(img_hsv, cv2.COLOR_HSV2RGB)
    return img_rgb


def adjust_vibrance(image, vibrance: int):
    """
    调整自然饱和度
    """
    b, g, r = cv2.split(image)

    # 取色彩通道纬度 最大值和均值
    channel_max = np.amax(image, 2)
    channel_avg = np.mean(image, 2)
    # max - avg
    df = np.subtract(channel_max, channel_avg)
    # 取绝对值
    abs_df = np.maximum(df, -df)
    # 调参
    adjust = -1 * 2 / 255 * vibrance / 100
    amt = np.multiply(abs_df, np.full_like(a=abs_df, fill_value=adjust))

    # 调整通道
    b = adjust_vibrance_rgb(b, channel_max, amt)
    g = adjust_vibrance_rgb(g, channel_max, amt)
    r = adjust_vibrance_rgb(r, channel_max, amt)

    img_merge = cv2.merge([r, b, g])
    return img_merge


def adjust_sharpen(image, sharpen: int):
    """
    调整锐度
    """
    amt = sharpen / 50
    # 调整内核参数
    kdata = np.array([[0, -amt, 0], [-amt, 4 * amt + 1, -amt], [0, -amt, 0]], np.float32)
    brightness_img = cv2.filter2D(image, -1, kdata)
    return brightness_img


def auto_enhancement(image):
    """
    自动增强(直方图均值化方案)
    """
    ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCR_CB)
    channels = cv2.split(ycrcb)
    cv2.equalizeHist(channels[0], channels[0])  # equalizeHist(in,out)
    cv2.merge(channels, ycrcb)
    img_eq = cv2.cvtColor(ycrcb, cv2.COLOR_YCR_CB2BGR)
    return img_eq


def convert_pic_thumbnail(enhancement_path, size="75x150"):
    """
    生成缩略图
    task_id: 标识id，用于拼接缩略图文件：thumbnail_{原文件}
    path: 需要生成缩略图的图片目录
    file_name: 文件名称前缀
    size：缩略图大小
    """
    thumbnail_path = enhancement_path.replace("enhancement_", "thumbnail_")
    thumbnail_path = ".".join(thumbnail_path.split(".")[:-1]) + ".jpg"
    script = f"""convert '{enhancement_path}' -resize {size} -quality 75 '{thumbnail_path}'"""
    print(f"start async cp file: {script}")
    return Popen(script, shell=True).wait()


def save_enhancement_picture(file_path, enhancement_path, image):
    """
    保存增强后的图片
    """
    # 清除原照片
    os.remove(file_path)
    # 保存增强后照片
    cv2.imwrite(enhancement_path, image)
    # 生成缩略图
    convert_pic_thumbnail(enhancement_path)


def run_main(path: str, file: str, para: dict):
    """
    运行图片增强
    :param path：图片文件夹路径
    :param file：图片
    :param para：调整参数
    """
    LOG.info(f"begin {file} enhancement...")
    print(f"begin {file} enhancement...")
    file_path = os.path.join(path, file)
    image = cv2.imread(file_path).copy()
    enhancement_image = file if file.startswith("enhancement") else "enhancement_" + file
    enhancement_path = os.path.join(path, enhancement_image)

    # 色调
    hue = para.get("hue")
    # 对比度
    contrast = para.get("contrast")
    # 亮度
    brightness = para.get("brightness")
    # 饱和度
    saturation = para.get("saturation")
    # 自然饱和度
    vibrance = para.get("vibrance")
    # 锐度
    sharpen = para.get("sharpen")
    # 自动增强
    auto = para.get("auto")

    if auto in ("true", "True"):
        image = auto_enhancement(image)
    else:
        if hue and hue != 0:
            image = adjust_hue(image, hue)
        if contrast and contrast != 0:
            image = adjust_contrast(image, contrast)
        if brightness and brightness != 0:
            image = adjust_brightness(image, brightness)
        if saturation and saturation != 0:
            image = adjust_saturation(image, saturation)
        if vibrance and vibrance != 0:
            image = adjust_vibrance(image, vibrance)
        if sharpen and sharpen != 0:
            image = adjust_sharpen(image, sharpen)
    save_enhancement_picture(file_path, enhancement_path, image)
    return f"{file} 成功"
