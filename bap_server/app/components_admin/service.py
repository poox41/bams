# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/3/28 下午13:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import re
import json
import logging
from sqlalchemy import func, or_

from app.auth.auth import require_platform_admin
from flask_babel import lazy_gettext as gettext
from app.config.common import config
from app.utils.common import PaginationHandler
from app.utils import file_storage
from app.utils.api_exception import ForbiddenException, ConflictException, NotFoundException, APIException
from app.storage.database import sqlalchemy_session
from app.algorithm_visualize.models import ComponentModel, ComponentStatusEnum, ComponentSourceEnum, PublicEnum
from app.algorithm_visualize.models import BUILD_IN_COMPONENT_NOS, DATA_TYPES, FIELD_TYPES
from app.blob.service import confirm_frontend_upload_file, gen_download_file_url, get_single_file_detail


LOG = logging.getLogger(__name__)


def list_components_admin(space_id, first_cat="", second_cat="", name=""):
    """
    获取组件列表
    """
    with sqlalchemy_session() as session:
        components = (
            session.query(
                ComponentModel.name,
            )
            .filter()
            .group_by(ComponentModel.name)
        )
        if name:
            components = components.filter(ComponentModel.name.ilike("%{}%".format(name.replace("%", r"\%"))))
        if first_cat:
            components = components.filter(ComponentModel.first_category_id == first_cat)
        if second_cat:
            components = components.filter(ComponentModel.second_category_id == second_cat)
        components = components.order_by(func.max(ComponentModel.updated_at).desc())
        if not components:
            raise NotFoundException(gettext("No components for this AI framework or this category"))
    name_list = [component.name for component in components]

    components = (
        session.query(ComponentModel)
        .filter(ComponentModel.name.in_(name_list))
        .order_by(ComponentModel.updated_at.desc())
        .all()
    )
    p = PaginationHandler(components)

    return p


def check_component_exists_by_name(name):
    with sqlalchemy_session() as session:
        train = (
            session.query(ComponentModel)
            .filter(
                ComponentModel.name == name,
            )
            .first()
        )
        return True if train else False


def get_component_no():
    with sqlalchemy_session() as session:
        train = session.query(ComponentModel).filter().order_by(ComponentModel.created_at.desc()).first()
        return int(train.no)


def get_component_storage_path(upload_id, ctype):
    """
    获取组件代码存放路径
    """
    base_path = config.COMPONENTS_BASE_PATH
    cpath = file_storage.join(base_path, ctype)

    file_storage.makedirs(cpath, ignore_errors=True)
    # 处理组件模板文件
    file_obj = confirm_frontend_upload_file(upload_id, cpath)
    return file_storage.join(cpath, file_obj.filename)


def create_component_admin(space_id, component_data):
    """
    function: 创建组件
    """
    with sqlalchemy_session() as session:
        name = component_data.get("name")
        # 组件no自动生成
        component_no = get_component_no()
        if check_component_exists_by_name(name):
            raise ConflictException(gettext("component with name {} already exists").format(name))
        cpath = get_component_storage_path(component_data.get("file_id"), component_data.get("type"))

        if not any(
            [
                component_data.get("run_params", []),
                component_data.get("input_params", []),
                component_data.get("output_params", []),
            ]
        ):
            raise ForbiddenException(gettext("component is not checked"))
        component = ComponentModel(
            name=name,
            source=ComponentSourceEnum.Customize,
            type=component_data.get("type"),
            path=cpath,
            file_id=component_data.get("file_id"),
            status=component_data.get("status"),
            is_public=PublicEnum.Protect,
            # 项目组ID 只做记录不做业务处理20220509
            space_id=space_id,
            framework_id=component_data.get("framework_id"),
            version=component_data.get("version", "").lower(),
            no=str(component_no + 1),
            description=component_data.get("description"),
            is_only_one=component_data.get("is_only_one"),
            run_params=component_data.get("run_params", []),
            input_params=component_data.get("input_params", []),
            output_params=component_data.get("output_params", []),
            first_category_id=component_data.get("first_category_id"),
            second_category_id=component_data.get("second_category_id"),
        )
        session.add(component)
        session.flush()

        LOG.info("{} component record created ! ".format(component.name))
        return {}, 201


def get_component_admin(space_id, component_id):
    """
    获取组件详情
    """
    with sqlalchemy_session() as session:
        component = (
            session.query(ComponentModel)
            .filter(
                # ComponentModel.space_id == space_id,
                ComponentModel.id
                == component_id,
            )
            .first()
        )
        if component and component.path:
            file_info = {"name": file_storage.basename(component.path), "url": gen_download_file_url(component.path)}
            setattr(component, "file_info", file_info)
        return component


def delete_component_admin(space_id, component_id):
    component = get_component_admin(space_id, component_id)
    if not component:
        raise NotFoundException(gettext("component with id {} does not exists".format(component_id)))
    # 内置模板禁止更改
    if component.source == ComponentSourceEnum.BuildIn:
        raise ForbiddenException(gettext("Built-in component is not allowed to be deleted"))

    with sqlalchemy_session() as session:
        component.delete()
        session.add(component)

    return (), 200


def save_component_admin(space_id, component_id, component_data):
    """
    更新组件信息
    """
    component = get_component_admin(space_id, component_id)
    if not component:
        raise NotFoundException(gettext("component with id {} does not exists".format(component_id)))
    # 内置组件禁止更改
    if component.source == ComponentSourceEnum.BuildIn:
        raise ForbiddenException(gettext("Built-in component is not allowed to be modified"))
    with sqlalchemy_session() as session:
        if component_data.get("name"):
            if component_data.get("name") != component.name:
                if check_component_exists_by_name(component_data.get("name")):
                    raise ConflictException(
                        gettext("component with name {} already exists").format(component_data.get("name"))
                    )
            component.name = component_data.get("name")
        if component_data.get("version"):
            component.version = component_data.get("version")
        # file_id 处理
        if component_data.get("file_id"):
            cpath = get_component_storage_path(component_data.get("file_id"), component.type)
            component.path = cpath
            component.file_id = component_data.get("file_id")
        # 适配描述信息清空操作
        component.description = component_data.get("description", "")
        is_only_one = False
        if component_data.get("is_only_one"):
            is_only_one = True
        component.is_only_one = is_only_one
        if component_data.get("status"):
            component.status = component_data.get("status")
        if component_data.get("first_category_id"):
            component.first_category_id = component_data.get("first_category_id")
        if component_data.get("second_category_id"):
            component.second_category_id = component_data.get("second_category_id")
        # 参数可能会清空
        component.run_params = component_data.get("run_params")
        component.input_params = component_data.get("input_params")
        component.output_params = component_data.get("output_params")
        session.add(component)
        session.flush()

    return {}, 200


def check_component_params(cpath):
    if not cpath:
        return {}
    # try:
    with file_storage.read(cpath, "r") as f:
        # with open(cpath, mode="r", encoding="utf-8") as f:

        # 读取代码, 当前只进行参数文档校验
        # 读取模板参数json
        doc_params = re.search(r"(?<=(@doc_start))([\s\S]*)?(?=(@doc_end))", f.read())
        if not doc_params:
            raise ForbiddenException(gettext("component_prams_doc can't be null"))
        params = doc_params.group()
        try:
            params_dic = json.loads(params)
        except Exception as e:
            raise APIException(gettext(str(e)))
        # 进行校验
        for k, v in params_dic.items():
            if k == "run_params" and v:
                for p in v:
                    if p.get("field") not in FIELD_TYPES:
                        p["error"] = "the field is not be allowed"
            if v:
                for p in v:
                    if p.get("type") not in DATA_TYPES:
                        p["error"] = "the data_type is not be allowed"
        return params_dic

    # except Exception as e:
    #     LOG.error("parse component params failed {}".format(str(e)))


def check_component_admin(space_id, file_id):
    """
    组件模板校验
    """
    file_obj = get_single_file_detail(file_id)
    if not file_obj:
        raise NotFoundException(gettext("the file with {} not found".format(id)))
    params_dic = check_component_params(file_obj.get("file_path"))
    fie_content = ""
    with file_storage.read(file_obj.get("file_path"), "r") as f:
        # with open(file_obj.get("file_path"), mode='r', encoding="utf-8") as f:
        fie_content = f.read()

    data = {"params_info": params_dic, "file_content": fie_content}
    return data, 200


def manage_component_admin(space_id, component_id, manage_params):
    """
    组件上下线/唯一设置
    """
    component = get_component_admin(space_id, component_id)
    if not component:
        raise NotFoundException(gettext("component with id {} does not exists".format(component_id)))

    # 内置组件禁止更改
    if component.source == ComponentSourceEnum.BuildIn:
        raise ForbiddenException(gettext("Built-in component is not allowed to be modified"))

    # 管理操作解析
    action = ""
    value = ""
    if manage_params["action"] == "enable":
        action = "status"
        if manage_params["value"] == "0":
            value = ComponentStatusEnum.Unable
        if manage_params["value"] == "1":
            value = ComponentStatusEnum.Enable

    elif manage_params["action"] == "only":
        action = "is_only_one"
        if manage_params["value"] == "0":
            value = False
        if manage_params["value"] == "1":
            value = True

    with sqlalchemy_session() as session:
        setattr(component, action, value)
        session.add(component)
        session.flush()
    return {}, 200
