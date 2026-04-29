#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: mingbo.xing
@contact: mingbo.xing@daocloud.io
@time: 2022/3/29 2:32 下午
"""

import json
import logging
from videoframe_tool import run_amin
from multiprocessing import Pool, cpu_count
import argparse
import os

LOG = logging.getLogger(__name__)


parser = argparse.ArgumentParser(
    prog="videoframe", prefix_chars="-", description="This is a video frame extraction program"
)

parser.add_argument(
    "-p",
    "--types",
    type=str,
    help="video frame type. If 'interval' draws a frame every few seconds If 'exact', draw frames at the matching point in time",
)
parser.add_argument(
    "-t",
    "--time",
    type=str,
    help="Timepoint. If 'type=interval' means interval in seconds. If 'type=exact' ',' comma separates multiple time points.",
)

parser.parse_args()

args = vars(parser.parse_args())

types = args.get("types")
times = args.get("time")

if not (times and types):
    raise Exception(f"Parameter error")

print(f"types:{type(types)},{types}")
print(f"types:{type(times)},{times}")

MOUNT_PATH = os.getenv("MOUNT_PATH", "/tmp")

IMAGE_SUFFIX = ["jpg", "png", "tif", "jpeg"]
VIDEO_SUFFIX = ["mp4"]


def run():
    if not os.path.exists(MOUNT_PATH):
        LOG.error(f"not found {MOUNT_PATH}")
        raise FileExistsError(f"not found {MOUNT_PATH}")
    # 获取路径下所有的图片
    videos = []
    for file in os.listdir(MOUNT_PATH):
        if (
            os.path.isfile(os.path.join(MOUNT_PATH, file))
            and file.split(".")[-1] in VIDEO_SUFFIX
            and not file.startswith("thumbnail")
        ):
            videos.append(file)
    p = Pool(cpu_count())
    res_l = []
    LOG.info("----------begin----------")
    print("----------begin----------")
    for video in videos:
        print(f"begin frame {video}")
        res = p.apply_async(run_amin, args=(MOUNT_PATH, video, types, times))
        res_l.append(res)
    p.close()
    p.join()
    for i in res_l:
        LOG.info(i.get())
        print(i.get())
    LOG.info("----------end----------")
    print("----------end----------")
    return


if __name__ == "__main__":
    run()
