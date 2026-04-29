# Copyright (c) 2017, DaoCloud
#
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without modification,
# are permitted provided that the following conditions are met:
#
#     * Redistributions of source code must retain the above copyright notice,
#       this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright notice,
#       this list of conditions and the following disclaimer in the documentation
#       and/or other materials provided with the distribution.
#     * Neither the name of csp nor the names of its contributors
#       may be used to endorse or promote products derived from this software
#       without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
# CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
# EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
# PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
# PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
# LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
# NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

# -*- coding: utf-8 -*-

import logging
import os
import json
import cv2
import numpy as np

from subprocess import Popen

from flask_babel import gettext

from app.config.common import config
from app.utils import file_storage
from shapely.geometry import Polygon
from app.utils.enums import EnumType

LOG = logging.getLogger(__name__)


class DataTypeEnum(EnumType):
    """数据类型对应文件"""

    # 图片
    IMG_FILE = ("image", ["jpg", "png", "tif", "jpeg"])
    # 文本
    TEXT_FILE = ("text", ["txt", "csv"])
    # 视频
    VIDEO_FILE = ("video", ["mp4"])
    # 音频
    AUDIO_FILE = ("audio", ["mp3"])
    # 标签文件
    LABELS = ("labels", ["json", "xml", "txt"])


IMAGE_SUFFIX = DataTypeEnum.value_label[DataTypeEnum.IMG_FILE]

SUPPORT_FILE_SUFFIX = (
    IMAGE_SUFFIX + DataTypeEnum.value_label[DataTypeEnum.TEXT_FILE] + DataTypeEnum.value_label[DataTypeEnum.VIDEO_FILE]
)


def batch_convert_pic_thumbnail(task_id, path, size="75x150"):
    """P
    异步批量生成缩略图
    task_id: 标识id，用于拼接缩略图文件：thumbnail_{原文件}
    path: 需要生成缩略图的图片目录
    size：缩略图大小
    """
    tmp_jpg_dir = file_storage.join(config.TEMP_IMG_DIR, task_id)
    if not file_storage.exists(tmp_jpg_dir):
        file_storage.makedirs(tmp_jpg_dir)
    script = (
        f"""for file in `ls {path}|grep -E '({"|".join(IMAGE_SUFFIX)})$'`;do convert {path}/$file -resize {size} -quality 75 {tmp_jpg_dir}/"""
        + "thumbnail_${file%.*}.jpg;done"
    )

    LOG.info(f"start async cp file {script}")
    return Popen(script, shell=True)


def batch_convert_pic_all_thumbnail(task_id, path, size="75x150"):
    """P
    异步批量生成缩略图
    task_id: 标识id，用于拼接缩略图文件：thumbnail_{原文件}
    path: 需要生成缩略图的图片目录
    size：缩略图大小
    """
    tmp_jpg_dir = file_storage.join(config.TEMP_IMG_DIR, task_id)
    if not file_storage.exists(tmp_jpg_dir):
        file_storage.makedirs(tmp_jpg_dir)
    script = (
        f"""for file in `find {path} -type f|grep -E '({"|".join(IMAGE_SUFFIX)})$'`;do """
        + """file_name=${file##*/};"""
        + f"""convert $file -resize {size} -quality 75 {tmp_jpg_dir}/"""
        + """thumbnail_${file_name%.*}.jpg;done"""
    )
    LOG.info(f"start async cp all file {script}")
    return Popen(script, shell=True)


def convert_pic_thumbnail(task_id, path, file_name, size="75x150"):
    """
    生成缩略图
    task_id: 标识id，用于拼接缩略图文件：thumbnail_{原文件}
    path: 需要生成缩略图的图片目录
    file_name: 文件名称前缀
    size：缩略图大小
    """
    tmp_jpg_dir = file_storage.join(config.TEMP_IMG_DIR, task_id)
    if not file_storage.exists(tmp_jpg_dir):
        file_storage.makedirs(tmp_jpg_dir)
    script = f"""convert '{path}' -resize {size} -quality 75 {tmp_jpg_dir}/""" + f"""'thumbnail_{file_name}'"""
    LOG.info(f"start async cp all file {script}")
    return Popen(script, shell=True)


def batch_async_cp_file(origin_path, dst_path):
    """批量异步复制文件

    Args:
        origin_path ([type]): [description]
        dst_path ([type]): [description]
    """
    script = f"""for file in `ls {origin_path}|grep -E '({"|".join(SUPPORT_FILE_SUFFIX)})$'`;do cp {origin_path}/$file {dst_path}/$file;done"""
    LOG.info(f"start async cp file {script}")
    return Popen(script, shell=True)


def batch_wait_cp_file(origin_path, dst_path, file_type=SUPPORT_FILE_SUFFIX, match_start=None, word=None):
    """批量复制文件 等待

    Args:
        origin_path ([type]): [description]
        dst_path ([type]): [description]
        file_type：[tif,jpg]
        match_start: just 取正 取反 opposite
        word: 首字母匹配的单词
    """
    # 过滤文件复制
    match_str = ""
    if match_start and word:
        if match_start == "just":
            match_str = f" | grep -E '^{word}'"
        elif match_start == "opposite":
            match_str = f" | grep -v '^{word}'"
    script = f"""for file in `ls {origin_path}|grep -E '({"|".join(file_type)})$'{match_str}`;do cp {origin_path}/$file {dst_path}/$file;done"""
    LOG.info(f"start async cp file {script}")
    return Popen(script, shell=True).wait()


def batch_async_cp_file_only(origin_path, dst_path):
    """批量异步复制文件到文件夹，处理文件名为特殊字符无法copy的情况

    Args:
        origin_path ([type]): [description]
        dst_path ([type]): [description]
    """
    script = f"""cp -f '{origin_path}' '{dst_path}'"""
    LOG.info(f"start async cp  {script}")
    return Popen(script, shell=True)


def batch_async_cp_all_file(origin_path, dst_path):
    """批量异步复制所有文件

    Args:
        origin_path ([type]): [description]
        dst_path ([type]): [description]
    """
    script = f"""for file in `ls {origin_path}`;do cp -r {origin_path}/$file {dst_path};done"""
    LOG.info(f"start async cp file {script}")
    return Popen(script, shell=True)


def get_pic_thumbnail_path(task_id, origin_file_name):
    """获取缩略图地址
    task_id: 标识id，用于拼接缩略图文件：thumbnail_{原文件名}.jpg
    origin_file_name: 原图名字
    return: 空或者缩略图路由
    """
    filename = ".".join(origin_file_name.split(".")[:-1])
    thumbnail_img_dir = file_storage.join(config.TEMP_IMG_DIR, task_id, f"thumbnail_{filename}.jpg")
    return thumbnail_img_dir if file_storage.exists(thumbnail_img_dir) else ""


def get_pic_thumbnail_url(task_id, origin_file_name):
    """获取缩略图地址
    task_id: 标识id，用于拼接缩略图文件：thumbnail_{原文件名}.jpg
    origin_file_name: 原图名字
    return: 空或者缩略图路由
    """
    filename = ".".join(origin_file_name.split(".")[:-1])
    thumbnail_img_dir = file_storage.join(config.TEMP_IMG_DIR, task_id, f"thumbnail_{filename}.jpg")
    return thumbnail_img_dir if file_storage.exists(thumbnail_img_dir) else ""


def convert_tif2png(file, temp_png):
    """
    tif文件转png
    """
    os.system(f"convert '{file}' '{temp_png}'")


def convert_tif2jpg(file, temp_jpg):
    """
    tif文件转jpg
    """
    os.system(f"convert '{file}' '{temp_jpg}'")


def image_annotation_normalize(point, width, heigth):
    """
    标注坐标转标准格式
    point: 顺时针4个点坐标
    width: 图片宽
    heigth: 图片高
    """
    if len(point) != 4:
        return json.dumps(point)
    m_width = point[1][0] - point[0][0]
    m_heigth = point[2][1] - point[1][1]
    x_center = m_width / 2 + point[0][0]
    y_center = m_heigth / 2 + point[1][1]
    return (
        round(x_center / width, 6),
        round(y_center / heigth, 6),
        round(m_width / width, 6),
        round(m_heigth / heigth, 6),
    )


# 计算多边形面积
def poly_area(point):
    print(point)
    coords = np.array(point)
    x, y = coords[:, 0], coords[:, 1]
    return 0.5 * np.abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def calculate_graphics_area(point: list):
    """
    计算图形面积
    point: 顺时针4个点坐标
    """
    area = -1
    if len(point) >= 3:
        # np 方法
        # poly_area(point)
        area = Polygon(point).area
    return area


def video_save_image(video_path: str, output_dir: str, seconds=1, start_time=0, end_time=0, cycle=False):
    """
    视频抽帧保存为图片
    video_path: 视频路径
    output_dir: 输出的文件夹
    seconds: 秒间隔
    start_time: 开始时间 s
    end_time： 结束时间 s
    cycle: ture 循环抽取，false 从开始时间抽单张
    """
    video_name = file_storage.basename(video_path)
    file_name = ".".join(video_name.split(".")[:-1])
    if not file_storage.exists(output_dir):
        file_storage.makedirs(output_dir)

    # 读取视频
    vidcap = cv2.VideoCapture(file_storage.path_hijack(video_path))
    # 获取视频每秒的帧数
    fps = int(vidcap.get(cv2.CAP_PROP_FPS))
    if not vidcap.isOpened():
        LOG.warning(gettext("file is corrupted"))
        return
    frameToStart = start_time * fps
    frametoStop = end_time * fps
    # 设置读取的位置,从第几帧开始读取视频
    vidcap.set(cv2.CAP_PROP_POS_FRAMES, frameToStart)
    # 获取第一帧
    success, image = vidcap.read()

    file_list = []
    if cycle:
        count = frameToStart
        while success and frametoStop >= count:
            # 每second秒保存一次
            if count % (fps * seconds) == 0:
                save_path = os.path.join(
                    output_dir, f"{file_name}_" + str(int((count - frameToStart) / (fps * seconds)) + 1) + ".jpg"
                )
                cv2.imwrite(save_path, image)
                file_list.append(file_storage.basename(save_path))
            # 每次读取一帧
            success, image = vidcap.read()
            count += 1
    else:
        save_path = os.path.join(output_dir, f"{file_name}.jpg")
        cv2.imwrite(save_path, image)
        file_list.append(file_storage.basename(save_path))
    # 关闭文件
    vidcap.release()
    return file_list


if __name__ == "__main__":
    # print(image_annotation_normalize([[16, 2], [116, 2], [116, 43], [16, 43]], 256, 64))
    print("start")
    point = [[0, 0], [0, 2], [2, 2], [2, 1], [1, 1]]
    area = calculate_graphics_area(point)
    print(area)
