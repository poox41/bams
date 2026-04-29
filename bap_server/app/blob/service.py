import base64
import time
from tkinter.messagebox import NO
import uuid
import os

import jwt
from flask import g, request, Response, stream_with_context

from app.auth.oauth2 import TOKEN_SECRET_KEY
from app.blob.models import StorageType, UploadFileModel, FileType, FileStatus
from app.config.common import config
from app.blob.schema import ResourceSchema
from app.space.models import Space
from app.storage.database import sqlalchemy_query, sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import NotFoundException
from flask_babel import lazy_gettext as gettext
from urllib.parse import quote


def confirm_frontend_upload_file(upload_id, new_path, filename=None, file_type=FileType.Normal):
    """
    确认前端上传的文件被使用，将按文件类型转存到指定目录，否则只是放在tmp目录
    注意： 所有的业务检查完之后再调用该方法
    second_dir： 是否有次级存储目录，格式"xxx/xxx" or "xxxx"
    file_type： 文件类型，不同类型将放在不同目录
    real_name_storage： 是否真实文件名存储
    """
    with sqlalchemy_session() as session:
        file_obj = session.query(UploadFileModel).filter(UploadFileModel.id == upload_id).first()
        if not file_obj:
            raise NotFoundException(gettext("upload file {} not found").format(upload_id))
        # 确认过的记录将不再确认
        if file_obj.file_status != FileStatus.UnConfirm:
            return file_obj
        new_path = file_storage.join(new_path, filename if filename else file_obj.filename)
        file_storage.move_from_tmp(file_obj.file_path, new_path)
        file_obj.file_path = file_storage.path_release(new_path)
        file_obj.file_type = file_type
        file_obj.file_status = FileStatus.Allow
        session.add(file_obj)
    return file_obj


def string_or_bytes_local_storage(path, content, file_type=FileType.Normal):
    """
    字符串或者bytes内容的本地存储
    content: 文件内容（字符串or字节）
    filename: 文件名称
    file_type: 文件类型FileType 枚举值
    """
    filename = os.path.basename(path)
    suffix = filename.split(".")[-1]
    record_id = str(uuid.uuid4())

    # 写入到文件
    with file_storage.write(path) as f:
        f.write(content)

    # 获取文件大小
    size = os.stat(path).st_size
    with sqlalchemy_session() as session:
        file = UploadFileModel(
            id=record_id,
            filename=filename,
            file_type=file_type,
            suffix=suffix,
            file_path=file_storage.path_release(path),
            file_size=size,
            storage_type=StorageType.NFS,
        )
        session.add(file)
    return record_id


def get_files_detail(ids):
    """
    批量返回上传文件的基本信息
    ids: 文件id组
    """
    if not ids:
        return {}
    with sqlalchemy_query() as session:
        file_obj = (
            session.query(UploadFileModel)
            .filter(UploadFileModel.id.in_(ids))
            .order_by(UploadFileModel.created_at.desc())
            .all()
        )
        for i in file_obj:
            setattr(i, "url", gen_download_file_url(upload_obj=i))
    return {i.id: ResourceSchema().dump(i).data for i in file_obj}


def get_single_file_detail(id):
    """
    返回单个上传文件的基本信息
    ids: 文件id组
    """
    if not id:
        return {}
    with sqlalchemy_query() as session:
        file_obj = session.query(UploadFileModel).filter(UploadFileModel.id == id).first()
        if not file_obj:
            return {}
        setattr(file_obj, "url", gen_download_file_url(upload_obj=file_obj))
    return ResourceSchema().dump(file_obj).data


def get_static_file(second_dir, file_name):
    """二进制流的形式返回静态文件，static下的

    Args:
        file_name ([str]]): [名称]
    """
    file_path = os.path.join(config.STATIC_DIR, "files", second_dir, file_name)
    if not os.path.exists(file_path):
        raise NotFoundException(gettext("file not exists"))
    return get_file_stream(file_path)


def get_file_stream(file_path, filename=None):
    """统一返回文件流"""
    if not filename:
        filename = os.path.basename(file_path)

    def generate_file(block_size=40960):
        with file_storage.read(file_path, mode="rb") as fd:
            while True:
                chunk = fd.read(block_size)
                if not chunk:
                    break
                yield chunk

    res = Response(stream_with_context(generate_file()))
    res.headers["Content-Type"] = "application/octet-stream"
    res.headers["Cache-Control"] = "no_store"
    res.headers["Content-Disposition"] = "attachment; filename*=UTF-8''{}".format(quote(os.path.basename(filename)))
    return res


def get_dir_tree(path):
    """生成目录树结构"""
    meta = file_storage.list_dir_tree(path)
    return file_storage.parse_dir_tree2json(meta)["data"]


def gen_download_file_url(path=None, upload_id=None, filename=None, upload_obj=None, timeout=36000):
    """生成文件下载路由
    path: 文件所在路径
    filename：文件下载时是否重命名
    timeout：文件的超时时间设置
    """
    payload = {"timeout": time.time() + 36000}
    token = jwt.encode(payload, TOKEN_SECRET_KEY, algorithm="HS256").decode("utf-8")

    # 判断当前是否租户视图
    base_url = "/v1/blobs"
    if g.space:
        base_url = f"/v1/spaces/{g.space.id}/blobs"
    if path:
        url = base_url + "/files" + file_storage.path_release(path)
    elif upload_id:
        with sqlalchemy_query() as session:
            file_obj = session.query(UploadFileModel).filter(UploadFileModel.id == upload_id).first()
            if not file_obj:
                return ""
        url = base_url + "/files" + file_storage.path_release(file_obj.file_path)
    elif upload_obj:
        url = base_url + "/files" + file_storage.path_release(upload_obj.file_path)
    else:
        return ""
    url = url + f"?token={token}"
    if filename:
        url = url + f"&filename={filename}"
    return url


def require_space_id(space_id):
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        if not space:
            raise NotFoundException(gettext("space does not exists"))
        return space


def check_space_id():
    space_id = request.view_args.get("space_id") if request.view_args else ""
    if space_id:
        # 校验space
        space = require_space_id(space_id)
        g.space = space
    else:
        g.space = None
    return


def get_public_path(path):
    """给公共文件区域目录或文件添加上所述目录区域前缀"""
    # 传入的目录需要去掉前缀“/“
    return file_storage.path_release(file_storage.join(config.PUBLIC_AREA, path.lstrip("/")))


def create_record(
    record_id,
    filename,
    suffix,
    file_path,
    file_type=FileType.Normal,
    file_size=0,
    storage_type="local",
    file_status=FileStatus.Allow,
):
    with sqlalchemy_session() as session:
        record = UploadFileModel(
            id=record_id,
            filename=filename,
            file_type=file_type,
            suffix=suffix,
            file_size=file_size,
            storage_type=storage_type,
            file_status=file_status,
            file_path=file_path,
        )
        session.add(record)
    return record
