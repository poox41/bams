import json
import logging
import os
from typing import Dict, List, NoReturn
from uuid import uuid4

import requests
from PIL import Image
from flask import request
from flask_babel import lazy_gettext as gettext
from marshmallow.compat import urlparse

from app.annotation.models import AnnotationTaskModel, AnnotationTypeEnum, TaskTypeEnum, TaskStatusEnum, \
    AnnotationFilesModel, AnnotationLabelsModel
from app.blob.service import gen_download_file_url
from app.config.common import config
from app.dataspace.models import DataWSStatusEnum, DataWorkSpaceModel, TaskType, DataToolEnum, DataSourceTypeEnum
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException, InternalServerError
from app.utils.common import FlaskThread, PaginationHandler
from app.utils.image_tools import (
    batch_async_cp_file,
    batch_convert_pic_thumbnail,
    get_pic_thumbnail_path,
    convert_tif2jpg,
    DataTypeEnum,
    video_save_image,
    convert_pic_thumbnail,
)
from app.utils.restful_client import RestClient

LOG = logging.getLogger(__name__)


def list_data_workspace(space_id, paginated=True):
    """列出space

    Args:
        space_id ([type]): [description]
    """
    with sqlalchemy_session() as session:
        name = request.args.get("name")
        if name:
            q = (
                session.query(DataWorkSpaceModel)
                .filter(
                    DataWorkSpaceModel.space_id == space_id,
                    DataWorkSpaceModel.name.ilike("%{}%".format(name.replace("%", "\%"))),
                )
                .from_self()
            )
        else:
            q = (
                session.query(DataWorkSpaceModel)
                .filter(DataWorkSpaceModel.space_id == space_id)
                .order_by(DataWorkSpaceModel.created_at.desc())
            )

        if paginated:
            data = PaginationHandler(q)
        else:
            data = q.all()
    return data


def create_data_workspace(space_id, obj):
    """创建数据工作区"""
    if obj.data_source_type == DataSourceTypeEnum.Api:
        # api创建的工作区
        return create_data_workspace_by_api(space_id, obj)
    if not file_storage.exists(obj.source_path):
        raise NotFoundException(gettext("not found source dir {}").format(obj.source_path))

    obj.id = str(uuid4())
    obj.status = DataWSStatusEnum.Creating
    # 隐藏目录前缀
    obj.dst_path = file_storage.path_release(file_storage.join(config.DATAWORKSPACE_AREA, obj.id))

    with sqlalchemy_session() as session:
        if (
            session.query(DataWorkSpaceModel)
            .filter(DataWorkSpaceModel.name == obj.name, DataWorkSpaceModel.space_id == space_id)
            .first()
        ):
            raise ConflictException(gettext("data workspace name already exists"))
        session.add(obj)

    # 获取真实目录去做图片处理
    source_path = file_storage.path_hijack(obj.source_path)
    dsp_path = file_storage.path_hijack(obj.dst_path)
    file_storage.makedirs(dsp_path, ignore_errors=True)

    p = FlaskThread(target=async_move_file, args=(source_path, dsp_path, obj.id))
    p.daemon = True
    p.start()
    return {}


def create_data_workspace_by_api(space_id: str, obj: DataWorkSpaceModel) -> Dict:
    """
    根据api创建工作区
    """
    if obj.data_source_type != DataSourceTypeEnum.Api:
        raise InternalServerError(gettext("Parameter erro"))
    obj.id = str(uuid4())
    obj.status, obj.dst_path = DataWSStatusEnum.Creating, file_storage.path_release(
        file_storage.join(config.DATAWORKSPACE_AREA, obj.id))
    with sqlalchemy_session() as session:
        if (session.query(DataWorkSpaceModel)
                .filter(DataWorkSpaceModel.name == obj.name, DataWorkSpaceModel.space_id == space_id).first()):
            raise ConflictException(gettext("data workspace name already exists"))
        session.add(obj)
    # 创建工作区目录
    file_storage.makedirs(obj.dst_path, ignore_errors=True)
    p = FlaskThread(target=async_download_and_move_file, args=(obj,))
    p.daemon = True
    p.start()
    return {}


def get_data_workspace_by_id(dataspace_id):
    """根据id获取数据工作区"""
    with sqlalchemy_session() as session:
        obj = session.query(DataWorkSpaceModel).filter(DataWorkSpaceModel.id == dataspace_id).first()
        if not obj:
            raise NotFoundException(gettext("data workspace not found"))
        # 动态更新工作台文件数量
        obj.file_count = len(file_storage.list_dir_file(obj.dst_path))
        session.add(obj)
        session.flush()
    return obj


def async_download_and_move_file(obj: DataWorkSpaceModel):
    """
    异步下载 远程文件 创建缩略图 创建标记任务
    """
    data_type = DataTypeEnum.IMG_FILE  # 文件类型为图片
    tags = set()  # 任务所有的标签
    annotation_file_list = []  # 所有标记文件记录
    annotation_info_list = []  # 所有的标记记录
    url_result = urlparse.urlparse(obj.source_path)
    query = ""
    if url_result.query:
        query = "?" + url_result.query
    # 使用RestClient 发送http请求
    http_status, api_data = RestClient(base_url=obj.source_path).request_get(path=url_result.path + query)
    if http_status > 300:
        LOG.warning("api {}  return httpstatus {} result {}", obj.source_path, http_status, api_data)
        return
    api_json = json.loads(api_data)
    if not api_json["count"]:
        LOG.warning("api return data is entity :{}", obj.source_path)
        return
    annotation_task = AnnotationTaskModel(
        id=str(uuid4()), source_path=obj.dst_path, name="IMGDetect",
        data_type=data_type,
        annotation_type=AnnotationTypeEnum.IMGDetect,  # 图片检测
        task_type=TaskTypeEnum.ALONE,  # 单人任务
        status=TaskStatusEnum.SUCCESS, manager=obj.user_name,
        workers=[],  # 没有worker
        data_workspace_id=obj.id, user_id=obj.user_id, user_name=obj.user_name, space_id=obj.space_id,
    )
    i = 1  # 图片索引
    for e in api_json["data"]:
        try:
            url = e["img_url"]
            image_name = str(i) + "_" + e["img_name"]  # 图片名加索引避免重复
            pic = requests.get(url)
            file_path = file_storage.join(obj.dst_path, image_name)
            with open(file_path, "wb") as f:
                f.write(pic.content)
                f.close()
            size = e["size"]
            annotation_file = AnnotationFilesModel(id=str(uuid4()), name=image_name, path=file_path,
                                                   index=i, annotation_task_id=annotation_task.id)
            # 图片尺寸
            if size and size["width"] and size["height"]:
                annotation_file.property = {"image_width": size["width"], "image_height": size["height"]}
            else:
                img_pillow = Image.open(file_path)  # 计算图片宽高
                annotation_file.property = {"image_width": img_pillow.width, "image_height": img_pillow.height}
            api_annotation_info = e["annotation_info"]
            if api_annotation_info and len(api_annotation_info) > 0:
                annotation_file.marked = True  # 文件有标记
                for info in api_annotation_info:
                    points = info["points"]  # 三维数组
                    shapes = {
                        "shapes": list(map(lambda point: {"points": point, "line_color": [255, 0, 0], "shape_text": "",
                                                          "shape_type": "rectangle"}, points))}
                    annotation_info = AnnotationLabelsModel(id=str(uuid4()),
                                                            name=info["label"], annotation_info=shapes,
                                                            annotation_file_id=annotation_file.id,
                                                            annotation_task_id=annotation_task.id)
                    annotation_info_list.append(annotation_info)
                    # 标签汇总
                    tags.add(info["label"])
            annotation_file_list.append(annotation_file)
            i += 1  # 文件索引自增
        except Exception as err:
            LOG.error("api get picture error {task_id}  {image} ", annotation_task.id, e, err)
    if len(annotation_file_list) == 0:
        with sqlalchemy_session() as session:
            # 更新工作区状态
            session.query(DataWorkSpaceModel).filter(DataWorkSpaceModel.id == obj.id).update(
                {"status": DataWSStatusEnum.Success, "file_count": i - 1})
        LOG.info("no file correct")
        return
    annotation_task.label_used = {"labels": list(tags)}  # 标签填充
    # 生成缩略图
    batch_convert_pic_thumbnail(obj.id, file_storage.join(obj.dst_path, "")).wait()
    annotation_task.total = i-1
    # 生成缩略图后添加路径
    for e in annotation_file_list:
        e.thumbnail_path = get_pic_thumbnail_path(e.annotation_task_id, e.name)
    with sqlalchemy_session() as session:
        # 更新工作区状态
        session.query(DataWorkSpaceModel).filter(DataWorkSpaceModel.id == obj.id).update(
            {"status": DataWSStatusEnum.Success, "file_count": i-1})
        # 插入任务
        session.add(annotation_task)
        session.flush()
    # 批量插入文件标记
    max_insert_size = 500
    batch_insert_file_record(max_insert_size, annotation_file_list)
    batch_insert_file_record(max_insert_size, annotation_info_list)


def batch_insert_file_record(max_insert_size: int, list_data: List) -> NoReturn:
    """
    批量插入标记文件以及标记
    """
    list_len = len(list_data)
    tm = list_len // max_insert_size  # 整除
    with sqlalchemy_session() as session:
        for i in range(tm):
            session.bulk_save_objects(list(list_data[i * max_insert_size:(i + 1) * max_insert_size]))
            session.flush()
        if len(list_data) % max_insert_size > 0:
            session.bulk_save_objects(list(list_data[tm * max_insert_size:list_len]))


def async_move_file(source_path, dst_path, dataspace_id):
    """异步创建缩略图"""
    if file_storage.storage_type() == "nfs":
        batch_async_cp_file(source_path, dst_path).wait()

        batch_convert_pic_thumbnail(dataspace_id, dst_path).wait()

    # 更新准确文件个数
    file_count = len(file_storage.list_dir_file(dst_path))

    with sqlalchemy_session() as session:
        session.query(DataWorkSpaceModel).filter(DataWorkSpaceModel.id == dataspace_id).update(
            {"status": DataWSStatusEnum.Success, "file_count": file_count}
        )
    LOG.info("update data workspace status {} success".format(dataspace_id))


def check_file_type(file_set, file_type):
    file_type_list = DataTypeEnum.value_label.get(file_type, [])
    intersection = set(file_type_list) & file_set
    if not intersection:
        raise BadRequestException(gettext("the file content does not match the data type"))
    return intersection


def list_tool_workspace_file(dataspace, file_type):
    """工作台图片列表"""
    files = file_storage.list_dir_file(dataspace.dst_path)
    file_set = set([file.split(".")[-1] for file in files])
    suffix = check_file_type(file_set, file_type)
    p = []
    for file in files:
        s = file.split(".")[-1]
        if s in suffix:
            p.append({"file_name": file})
    return p


def list_data_workspace_file(dataspace, file_type):
    """从工作台获取文件(不分页)

    Args:
        dataspace (工作区对象): [description]
        file_type ([type], optional): 文件类型. 例如：[tif, jpg].

    Returns:
        [type]: [description]
    """
    index = 1
    files = []
    for i in file_storage.list_dir_file(dataspace.dst_path):
        if (file_type and i.split(".")[-1] in file_type) or file_type is None:
            files.append({"index": index, "file": i})
            index += 1
    disable = True
    return [
        {"index": i["index"], "file_paths": gen_workspace_file_detail(dataspace.id, i["file"], disable)} for i in files
    ]


def pagelist_data_workspace_file(dataspace, file_name, file_type=None):
    """从工作台获取文件(分页)

    Args:
        dataspace (工作区对象): [description]
        file_type ([type], optional): 文件类型. 例如：[tif, jpg].
        file_name (文件名)

    Returns:
        [type]: [description]
    """

    if file_name:
        files = []
        file_path = file_storage.path_hijack(dataspace.dst_path)
        names = file_storage.search_file(file_path, file_name)
        index = 1
        for name in names:
            file = os.path.split(name)[-1]
            if (file_type and name.split(".")[-1] in file_type) or file_type is None:
                files.append({"index": index, "file": file})
                index += 1
    else:
        index = 1
        files = []
        for i in file_storage.list_dir_file(dataspace.dst_path):
            if (file_type and i.split(".")[-1] in file_type) or file_type is None:
                files.append({"index": index, "file": i})
                index += 1

    p = PaginationHandler(files)
    disable = True
    p.data = [
        {"index": i["index"], "file_paths": gen_workspace_file_detail(dataspace.id, i["file"], disable)} for i in p.data
    ]
    return p


# TODO 在这里兼顾视频文件和普通文本
def gen_workspace_file_detail(dataspace_id, file_name, disable=False):
    """获取数据工作区文件详情
    dataspace_id: 数据工作区id
    file_name: 文件名
    """
    # 在这里进行区分文件类别，做不同处理
    file_suffix = file_name.split(".")[-1]
    data = dict(
        filename=file_storage.basename(file_name),
        filepath=_gen_worksapce_detail_filepath(dataspace_id, file_storage.basename(file_name), disable=True),
        thumbnail_path="",
        enhancement_path="",
        file_url="",
        thumbnail_url="",
        enhancement_url="",
    )
    # 图片
    if file_suffix in DataTypeEnum.value_label[DataTypeEnum.IMG_FILE]:
        # 缩略图存储路径
        data["thumbnail_path"] = _gen_worksapce_detail_thumbnail_path(dataspace_id, data["filename"])
        # 图像增强文件存储路径
        data["enhancement_path"] = _gen_worksapce_detail_enhancement_path(dataspace_id, data["filename"])
        # 原始文件外链
        data["file_url"] = gen_download_file_url(data["filepath"])
        # 缩略图外链
        data["thumbnail_url"] = gen_download_file_url(data["thumbnail_path"]) or data["file_url"]
        data["enhancement_url"] = gen_download_file_url(data["enhancement_path"])
    # 视频
    elif file_suffix in DataTypeEnum.value_label[DataTypeEnum.VIDEO_FILE]:
        # 缩略图存储路径
        data["thumbnail_path"] = _gen_worksapce_video_thumbnail_path(dataspace_id, data["filepath"])
        # 原始文件外链
        data["file_url"] = gen_download_file_url(data["filepath"])
        # 缩略图外链
        data["thumbnail_url"] = gen_download_file_url(data["thumbnail_path"])
    # 文件
    elif file_suffix in DataTypeEnum.value_label[DataTypeEnum.TEXT_FILE]:
        # 原始文件外链
        data["file_url"] = gen_download_file_url(data["filepath"])
    # 音频
    elif file_suffix in DataTypeEnum.value_label[DataTypeEnum.AUDIO_FILE]:
        # 原始文件外链
        data["file_url"] = gen_download_file_url(data["filepath"])
    else:
        raise BadRequestException(gettext("this file is not supported"))

    return data


def _gen_worksapce_detail_filepath(dataspace_id, file_name, disable=True):
    """
    生成原始文件filepath
    dataspace_id: 工作区id
    file_name: 文件明
    disable: True 转化文件路径，False 返回原始路径
    """
    filepath = file_storage.path_hijack(file_storage.join(config.DATAWORKSPACE_AREA, dataspace_id, file_name))
    if not file_storage.exists(filepath):
        raise NotFoundException(gettext("filname {} does not exists").format(file_name))
    # 数据工作去临时文件目录
    dataspace_temp_dir = file_storage.join(config.TEMP_IMG_DIR, dataspace_id)
    if not file_storage.exists(dataspace_temp_dir):
        file_storage.makedirs(dataspace_temp_dir)

    if disable:
        # TODO 视频格式转换
        # 转换tif文件为jpg
        if filepath.endswith(".tif"):
            conver_file = ".".join(file_name.split(".")[:-1]) + ".jpg"
            conver_filepath = file_storage.path_hijack(file_storage.join(dataspace_temp_dir, conver_file))
            if not file_storage.exists(conver_filepath):
                # tif转jpg
                convert_tif2jpg(filepath, conver_filepath)

            return file_storage.path_release(conver_filepath)

    return file_storage.path_release(filepath)


def _gen_worksapce_video_thumbnail_path(dataspace_id, filepath):
    """
    获取视频缩略图地址
    """
    # 抽取视频第一帧到临时文件
    img_temp_dir = file_storage.join(config.TEMP_IMG_DIR, dataspace_id)

    # 有缩略图地址直接返回
    file_name = file_storage.basename(filepath)
    thumbnail_path = _gen_worksapce_detail_thumbnail_path(dataspace_id, file_name)
    if thumbnail_path:
        return thumbnail_path
    file_list = video_save_image(filepath, img_temp_dir)
    picture_name = file_list[0]
    picture_path = file_storage.join(img_temp_dir, picture_name)
    convert_pic_thumbnail(dataspace_id, picture_path, picture_name)
    return _gen_worksapce_detail_thumbnail_path(dataspace_id, file_name)


def _gen_worksapce_detail_thumbnail_path(dataspace_id, file_name):
    """生成缩略图文件filepath"""
    return file_storage.path_release(get_pic_thumbnail_path(dataspace_id, file_storage.basename(file_name)))


def _gen_worksapce_detail_enhancement_path(dataspace_id, file_name):
    """生成图像增强文件filepath"""
    filepath = file_storage.path_hijack(file_storage.join(config.DATAWORKSPACE_AREA, dataspace_id, file_name))
    if not file_storage.exists(filepath):
        raise NotFoundException(gettext("filepath {} does not exists").format(filepath))
    else:
        if filepath.endswith(".tif"):
            suffix = file_name.split(".")[-1]
            conver_file = file_name.replace(suffix, "jpg")
            enhancement_filename = "enhancement_" + conver_file
            d_file_path = file_storage.path_hijack(
                file_storage.join(file_storage.join(config.TEMP_IMG_DIR), dataspace_id, enhancement_filename)
            )
        else:
            d_file_path = file_storage.path_hijack(
                file_storage.join(file_storage.join(config.TEMP_IMG_DIR), dataspace_id, "enhancement_" + file_name)
            )
    if file_storage.exists(d_file_path):
        return file_storage.path_release(d_file_path)
    else:
        return ""


def get_tool_service(task_type):
    """标签栏"""
    d = []
    if task_type == TaskType.Workspace:
        d.append(DataToolEnum.TImgEnhancement)
        d.append(DataToolEnum.TImgBatchEnhancement)
        d.append(DataToolEnum.TVideoDrawFrame)
        return tool_service(d)
    if task_type == TaskType.ImgDetect:
        d.append(DataToolEnum.TImgEnhancement)
        d.append(DataToolEnum.TImgBatchEnhancement)
        d.append(DataToolEnum.TImgDetect)
        return tool_service(d)
    if task_type == TaskType.ImgClassification:
        d.append(DataToolEnum.TImgEnhancement)
        d.append(DataToolEnum.TImgBatchEnhancement)
        d.append(DataToolEnum.TImgClassification)
        return tool_service(d)
    if task_type == TaskType.TextDetect:
        d.append(DataToolEnum.TImgEnhancement)
        d.append(DataToolEnum.TImgBatchEnhancement)
        d.append(DataToolEnum.TTextDetect)
        return tool_service(d)
    if task_type == TaskType.TextClassification:
        d.append(DataToolEnum.TTextDetect)
        return tool_service(d)


def tool_service(tools_id):
    t = []
    icon_enhancement = "icon-xitong"
    icon_batch_enhancement = "icon-Batch"
    icon_other = "icon-shujubiaozhu"
    icon_video = "icon-gongzuotai "
    for tool in tools_id:
        tool_name = DataToolEnum.value_label.get(tool)
        if tool == DataToolEnum.TImgEnhancement:
            icon = icon_enhancement
        elif tool == DataToolEnum.TImgBatchEnhancement:
            icon = icon_batch_enhancement
        elif tool == DataToolEnum.TVideoDrawFrame:
            icon = icon_video
        else:
            icon = icon_other
        t.append({"tool_id": tool, "tool_name": tool_name, "size": "small", "icon": icon})
    return t


def delete_resource_data_workspace_file(dataspace_id, file_name):
    """
    清楚转换前的原始图片
    """
    filepath = file_storage.path_hijack(file_storage.join(config.DATAWORKSPACE_AREA, dataspace_id, file_name))
    if file_storage.exists(filepath):
        file_storage.delete(filepath, is_file=True)
    return


def multi_delete_data_workspace_file(space_id, dataspace_id, file_list):
    """
    批量删除工作区文件
    """
    for file_name in file_list:
        try:
            file = gen_workspace_file_detail(dataspace_id, file_name, disable=False)
        except Exception as e:
            LOG.warning(f"File {file_name} not found in dataspace {dataspace_id}")
            continue
        delete_data_workspace_file(file)
        # 清除tif工作区的原始图片
        delete_resource_data_workspace_file(dataspace_id, file_name)

    return {}, 200


def delete_data_workspace_file(file):
    """
    删除工作区下文件的所有附属文件
    """
    filepath = file.get("filepath")
    thumbnail_path = file.get("thumbnail_path")
    enhancement_path = file.get("enhancement_path")
    if file_storage.exists(filepath):
        file_storage.delete(filepath, is_file=True)
    if file_storage.exists(thumbnail_path):
        file_storage.delete(thumbnail_path, is_file=True)
    if file_storage.exists(enhancement_path):
        file_storage.delete(enhancement_path, is_file=True)

    return


def delete_enhancement_picture(dataspace_id, file_name):
    """
    删除增强图片和缩略图
    """
    try:
        file = gen_workspace_file_detail(dataspace_id, file_name, disable=False)
    except Exception as e:
        LOG.warning(f"File {file_name} not found in dataspace {dataspace_id}")
        return
    thumbnail_path = file.get("thumbnail_path")
    enhancement_path = file.get("enhancement_path")
    if file_storage.exists(thumbnail_path):
        file_storage.delete(thumbnail_path, is_file=True)
    if file_storage.exists(enhancement_path):
        file_storage.delete(enhancement_path, is_file=True)
    # 再重生成原始缩略图
    convert_pic_thumbnail(dataspace_id, file_storage.path_hijack(file["filepath"]), file["filename"])
    return


def get_dataspace(space_id, data_workspace_id):
    with sqlalchemy_session() as session:
        dataspace = (
            session.query(DataWorkSpaceModel)
            .filter(DataWorkSpaceModel.space_id == space_id, DataWorkSpaceModel.id == data_workspace_id)
            .first()
        )
        if not dataspace:
            raise BadRequestException(gettext("The workspace was not found"))
    return dataspace
