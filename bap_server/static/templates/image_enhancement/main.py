#!/usr/bin/python
# -*- coding: utf-8 -*-
import json
import logging
from enhancement_tools import run_main
from multiprocessing import Pool, cpu_count

import os

LOG = logging.getLogger(__name__)

MOUNT_PATH = os.getenv("MOUNT_PATH", "/tmp")


ENHANCED_PARAMETERS = os.getenv(
    "ENHANCED_PARAMETERS",
    json.dumps({"hue": 0, "contrast": 0, "vibrance": 0, "sharpen": 0, "brightness": 0, "saturation": 0, "auto": 0}),
)
IMAGE_SUFFIX = ["jpg", "png", "tif", "jpeg"]


def run():
    enhanced_parameters = json.loads(ENHANCED_PARAMETERS)
    if not os.path.exists(MOUNT_PATH):
        LOG.error(f"not found {MOUNT_PATH}")
        raise FileExistsError(f"not found {MOUNT_PATH}")
    # 获取路径下所有的图片
    images = []
    for file in os.listdir(MOUNT_PATH):
        if os.path.isfile(os.path.join(MOUNT_PATH, file)) and file.split(".")[-1] in IMAGE_SUFFIX and not file.startswith("thumbnail"):
            images.append(file)
    p = Pool(cpu_count())
    res_l = []
    LOG.info("----------begin----------")
    print("----------begin----------")
    for image in images:
        res = p.apply_async(run_main, args=(MOUNT_PATH, image, enhanced_parameters))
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
