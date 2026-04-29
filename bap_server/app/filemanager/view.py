import os
import uuid
from app.blob.service import gen_download_file_url
from app.config.common import config
from app.filemanager.service import get_file_manager, upgrade
from flask import request
from app.space.space import get_space
from app.utils import file_storage

from app.utils.image_tools import convert_tif2jpg


def get_file_manager_view(space_id):
    return get_file_manager(space_id), 200


def tif2jpg_view(space_id):
    file = request.files["file"]
    file_id = str(uuid.uuid4())
    file_path = file_storage.join(config.TEMP_IMG_DIR, f"{file_id}.tif")
    if not file_storage.exists(config.TEMP_IMG_DIR):
        file_storage.makedirs(config.TEMP_IMG_DIR)
    file.save(file_path)
    conver_file = file_storage.join(config.TEMP_IMG_DIR, f"{file_id}.jpg")
    convert_tif2jpg(file_path, conver_file)
    return {"path": conver_file, "url": gen_download_file_url(conver_file)}, 200


def file_manager_upgrade_view(space_id):
    space = get_space(space_id)
    return upgrade(space)
