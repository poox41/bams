#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: mingbo.xing
@contact: mingbo.xing@daocloud.io
@time: 2022/3/29 2:32 下午
"""

import cv2
import os
from subprocess import Popen


def video_save_image(video_path: str, output_dir: str, seconds=1, start_time=None, end_time=None, cycle=False):
    """
    视频抽帧保存为图片
    video_path: 视频路径
    output_dir: 输出的文件夹
    seconds: 秒间隔
    start_time: 开始时间 s
    end_time： 结束时间 s
    cycle: ture 循环抽取，false 从开始时间抽单张
    """
    video_name = os.path.basename(video_path)
    print("---"*10)
    print(video_name)
    file_name = ".".join(video_name.split(".")[:-1])
    os.makedirs(output_dir, exist_ok=True)
    vidcap = cv2.VideoCapture(video_path)
    # 获取视频每秒的帧数
    fps = int(vidcap.get(cv2.CAP_PROP_FPS))
    print("fps: ", fps)
    # 判断文件是否能正常打开
    if not vidcap.isOpened():
        print("已损坏文件 无法正常打开")
        return
    # 查看视频时长
    rate = vidcap.get(5)
    frame_num = vidcap.get(7)
    duration = frame_num / rate
    print("duration:{}".format(duration))
    if end_time is not None and end_time > duration:
        print(end_time, duration)
        return

    # 开始帧 = 开始时间*帧率
    frameToStart = start_time * fps
    print("frameToStart: ", frameToStart)
    # 结束帧 = 结束时间*帧率

    frametoStop =(duration if end_time is None else end_time) * fps
    print("frameToStop: ", frametoStop)


    # 设置读取的位置,从第几帧开始读取视频
    vidcap.set(cv2.CAP_PROP_POS_FRAMES, frameToStart)
    print(vidcap.get(cv2.CAP_PROP_POS_FRAMES))  # 查看当前的帧数

    success, image = vidcap.read()  # 获取第一帧
    if cycle:
        count = frameToStart
        while success and frametoStop >= count:
            if count % (fps * seconds) == 0:  # 每second秒保存一次
                print(count, fps * seconds)
                save_path = os.path.join(output_dir, f"{file_name}_" + str(count // fps) + ".jpg")
                cv2.imwrite(save_path, image)
                convert_pic_thumbnail(save_path)
                print("Process %dth seconds: " % int((count // fps)), success)
            success, image = vidcap.read()  # 每次读取一帧
            count += 1
    else:
        if start_time is None:
            save_path = os.path.join(output_dir, f"{file_name}.jpg")
            cv2.imwrite(save_path, image)
            convert_pic_thumbnail(save_path)
        else:
            save_path = os.path.join(output_dir, f"{file_name}_{start_time}.jpg")
            cv2.imwrite(save_path, image)
            convert_pic_thumbnail(save_path)
    vidcap.release()
    return


def convert_pic_thumbnail(file_path, size="75x150"):
    """
    生成缩略图
    task_id: 标识id，用于拼接缩略图文件：thumbnail_{原文件}
    path: 需要生成缩略图的图片目录
    file_name: 文件名称前缀
    size：缩略图大小
    """
    file_name = os.path.basename(file_path)
    thumbnail_path = file_path.replace(file_name, f"thumbnail_{file_name}")
    thumbnail_path = ".".join(thumbnail_path.split(".")[:-1]) + ".jpg"
    script = f"""convert '{file_path}' -resize {size} -quality 75 '{thumbnail_path}'"""
    print(f"start async cp file: {script}")
    return Popen(script, shell=True).wait()


def run_amin(mount_path, video, types, times):

    video_path = os.path.join(mount_path, video)
    if types == "interval":
        # 固定间隔抽帧
        times = times.split(",")[0]
        video_save_image(video_path=video_path, output_dir=mount_path, seconds=int(times), start_time=0, cycle=True)
    elif types == "exact":
        time_list = times.split(",")
        for time in time_list:
            video_save_image(video_path=video_path, output_dir=mount_path, start_time=int(time), end_time=int(time))
    else:
        print("type error")


if __name__ == "__main__":
    run_amin("mount_path", "video", "types", "times")
