import logging
import os
import time
import uuid
from flask import request, Response, stream_with_context
from flask_babel import lazy_gettext as gettext
from urllib.parse import quote
from app.blob.service import (
    check_space_id,
    create_record,
    gen_download_file_url,
    get_file_stream,
    get_files_detail,
    get_single_file_detail,
)
from app.config.common import config
from app.utils import file_storage
from app.utils.api_exception import NotFoundException
from app.blob.models import FileStatus, FileType


def get_dap_developer_doc_view():
    """获取dap开发者文档"""
    file_path = os.path.join(config.STATIC_DIR, "files", "docs", "developer-standard.html")
    if not os.path.exists(file_path):
        raise NotFoundException(gettext("file not exists"))

    def generate_file(block_size=4096):
        with open(file_path, "rb") as fd:
            while True:
                chunk = fd.read(block_size)
                if not chunk:
                    break
                yield chunk

    res = Response(stream_with_context(generate_file()))
    res.headers["Content-Type"] = "text/html;charset=utf-8"
    return res


def get_static_file_view(second_dir, file_name):
    """二进制流的形式返回静态文件，static下的

    Args:
        file_name ([str]]): [名称]
    """
    file_path = os.path.join(config.STATIC_DIR, "files", second_dir, file_name)
    if not os.path.exists(file_path):
        raise NotFoundException(gettext("file not exists"))

    def generate_file(block_size=4096):
        with open(file_path, "rb") as fd:
            while True:
                chunk = fd.read(block_size)
                if not chunk:
                    break
                yield chunk

    res = Response(stream_with_context(generate_file()))
    res.headers["Content-Type"] = "application/octet-stream"
    res.headers["Cache-Control"] = "no_store"
    res.headers["Content-Disposition"] = "attachment; filename*=UTF-8''{}".format(quote(os.path.basename(file_path)))
    return res


def get_dir_tree_view(space_id):
    """生成目录树结构"""

    meta = file_storage.list_dir_tree(config.PUBLIC_AREA)
    return file_storage.parse_dir_tree2json(meta)["data"]


def download_file_view(space_id, dummy):
    """返回文件详情 租户视图"""
    # 检查生成 space_id
    check_space_id()
    token = request.args.get("token")
    filename = request.args.get("filename")
    if not file_storage.exists(dummy):
        raise NotFoundException(gettext("file {} not exists").format(dummy))
    return get_file_stream(dummy, filename=filename)


def download_upload_file_view(upload_id):
    """返回文件详情 非租户视图"""
    # 检查生成 space_id
    check_space_id()
    file = get_single_file_detail(upload_id)
    return get_file_stream(file["file_path"])


def file_upload_stream_view():
    record_id = str(uuid.uuid4())
    file_type = request.args.get("file_type", FileType.Tmp)
    filename = request.args.get("file_name", record_id)
    file_suffix = filename.split(".")[-1]
    if not file_storage.exists(config.UPLOAD_PATH):
        file_storage.makedirs(config.UPLOAD_PATH)
    # 存储的时候选择改写文件
    file_path = file_storage.join(config.UPLOAD_PATH, f"{record_id}.{file_suffix}")
    # 先写文件后，暂时只支持 application/octet-stream请求
    size = 0
    logging.info(f"start stream save to file {time.time()} record_id {record_id}")
    with open(file_path, "bw") as f:
        chunk_size = 40960
        while True:
            # 这种方式读取大文件将不会阻塞线程
            chunk = request.stream.read(chunk_size)
            length = len(chunk)
            if length == 0:
                break
            f.write(chunk)
            size += length
    logging.info(f"end stream save to file {time.time()} record_id {record_id}")
    record = create_record(
        record_id, filename, file_suffix, file_path, file_type, file_status=FileStatus.UnConfirm, file_size=size
    )
    return {"file_id": record.id}, 200
