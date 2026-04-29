import json
import logging

from flask import request
from flask_babel import gettext
from marshmallow.compat import urlparse

from app.annotation.models import AnnotationTaskModel
from app.auth.auth import get_current_user
from app.blob.service import get_public_path
from app.config.common import config
from app.dataspace.models import DataWorkSpaceModel, DataSourceTypeEnum
from app.dataspace.schema import DataWorkSpaceSchema, FileListSchema, FileName
from app.dataspace.service import (
    create_data_workspace,
    get_data_workspace_by_id,
    list_data_workspace,
    pagelist_data_workspace_file,
    gen_workspace_file_detail,
    get_tool_service,
    list_tool_workspace_file,
    list_data_workspace_file,
    multi_delete_data_workspace_file, delete_enhancement_picture,
)
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import NotFoundException, InternalServerError
from app.utils.image_tools import convert_pic_thumbnail, DataTypeEnum
from app.utils.restful_client import RestClient

LOG = logging.getLogger(__name__)


def list_data_workspace_view(space_id):
    """列出数据工作区"""
    return list_data_workspace(space_id)


def create_data_workspace_view(space_id):
    """创建数据工作区"""
    current_user = get_current_user()
    user_name = current_user.name
    user_id = current_user.id
    sc, _ = DataWorkSpaceSchema(exclude=("id", "created_at", "updated_at", "dst_path", "files")).load(
        request.get_json()
    )
    data_workspace = DataWorkSpaceModel(
        space_id=space_id,
        source_path=sc["source_path"] if sc["data_source_type"] == DataSourceTypeEnum.Api else get_public_path(
            sc["source_path"]),
        name=sc["name"],
        data_source_type=sc["data_source_type"],
        user_name=user_name,
        user_id=user_id,
    )
    return create_data_workspace(space_id, data_workspace)


def get_data_workspace_view(space_id, dataspace_id):
    """获取数据工作区详情"""
    obj = get_data_workspace_by_id(dataspace_id)
    return obj


def api_picture_redirect():
    """
    转发前端输入获取文件接口地址
    """
    redirect = request.args.get('redirect')
    if not redirect:
        raise InternalServerError(gettext("Parameter erro"))
    url_result = urlparse.urlparse(redirect)
    # 使用RestClient 发送http请求
    arg_dict = {}
    for k, v in request.args.items():
        if k != "redirect":
            arg_dict[k] = "".join(v)
    http_status, api_data = RestClient(base_url=redirect).request_get(path=url_result.path, get_args=arg_dict)
    api_data = json.loads(api_data)
    return {"http_status": http_status, "result": api_data}


def list_data_workspace_file_view(space_id, dataspace_id):
    """获取数据工作区"""
    obj = get_data_workspace_by_id(dataspace_id)
    file_name = request.args.get("file_name")
    file_type = request.args.get("file_type")
    suffix = DataTypeEnum.value_label.get(file_type, None)
    p = pagelist_data_workspace_file(obj, file_name, suffix)
    return p


def delete_data_workspace_view(space_id, dataspace_id):
    """删除数据工作区"""
    with sqlalchemy_session() as session:
        q = session.query(DataWorkSpaceModel).filter(DataWorkSpaceModel.id == dataspace_id).first()
        if q:
            # 删除目标路径
            file_storage.delete(q.dst_path)
            # TODO 删除标注任务
            labels = (
                session.query(AnnotationTaskModel).filter(AnnotationTaskModel.data_workspace_id == dataspace_id).all()
            )

            for label in labels:
                label.delete()
                session.add(label)
            q.delete()
    return {}, 200


def get_data_workspace_file_detail_view(space_id, dataspace_id, file_name):
    """获取工作区文件详情"""
    get_data_workspace_by_id(dataspace_id)
    return {"file_paths": gen_workspace_file_detail(dataspace_id, file_name, disable=True)}, 200


def save_enhancement_view(space_id, dataspace_id, file_name):
    """图像特征增强保存"""
    filepath = file_storage.path_hijack(file_storage.join(config.DATAWORKSPACE_AREA, dataspace_id, file_name))
    if not file_storage.exists(filepath):
        raise NotFoundException(gettext("filepath {} does not exists").format(filepath))
    else:
        if request.files:
            file = request.files["file"]
            temp_dir = file_storage.path_hijack(file_storage.join(config.TEMP_IMG_DIR, dataspace_id))
            if not file_storage.exists(temp_dir):
                file_storage.makedirs(temp_dir)
            suffix = file_name.split(".")[-1]
            conver_jpg = file_name.replace(suffix, "jpg")
            enhancement_pic_name = "enhancement_" + conver_jpg
            d_file_enhancement_path = file_storage.path_hijack(
                file_storage.join(config.TEMP_IMG_DIR, dataspace_id, enhancement_pic_name)
            )
            if file_name.endswith(".tif"):
                file.save(d_file_enhancement_path)
            else:
                enhancement_filename = "enhancement_" + file_name
                d_file_enhancement_path = file_storage.path_hijack(
                    file_storage.join(config.TEMP_IMG_DIR, dataspace_id, enhancement_filename)
                )
                file.save(d_file_enhancement_path)

            convert_pic_thumbnail(dataspace_id, d_file_enhancement_path, conver_jpg)
        return {}, 200


def get_tool_view(space_id, dataspace_id, task_type):
    """获取工具栏"""
    return get_tool_service(task_type)


def list_tool_file_view(space_id, dataspace_id, file_type):
    """工作台图片列表"""
    obj = get_data_workspace_by_id(dataspace_id)
    p = list_tool_workspace_file(obj, file_type)
    return p


def file_list_view(space_id, dataspace_id):
    """工作台文件列表"""
    file_type = request.args.get("file_type")
    obj = get_data_workspace_by_id(dataspace_id)
    suffix = DataTypeEnum.value_label.get(file_type, [])
    p = list_data_workspace_file(obj, suffix)
    if not p:
        return [{}], 200
    return p


def multi_delete_data_workspace_file_view(space_id, dataspace_id):
    """
    批量删除工作区内文件
    """
    file_list_Schema, _ = FileListSchema(only=("file_list",)).load(request.get_json())
    file_list = file_list_Schema.get("file_list")
    return multi_delete_data_workspace_file(space_id, dataspace_id, file_list)


def reset_data_workspace_file_view(space_id, dataspace_id):
    """
    复位增强过的图片
    """
    file_name_Schema, _ = FileName(only=("file_name",)).load(request.get_json())
    file_name = file_name_Schema.get("file_name")
    delete_enhancement_picture(dataspace_id, file_name)
    return {}, 200
