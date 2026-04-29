# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: service.py
@Software: PyCharm
@Time    : 2022/2/11 1:37 下午
"""
import logging
from flask import g
from pathlib import Path
from sqlalchemy import desc
from sqlalchemy import func, or_, and_
from flask_babel import lazy_gettext as gettext

from app.config.common import config
from app.utils import file_storage
from app.auth.auth import require_login, require_platform_admin
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import NotFoundException, ConflictException, ForbiddenException
from app.utils.common import PaginationHandler
from app.blob.service import confirm_frontend_upload_file, gen_download_file_url, get_single_file_detail
from app.algorithm_development.models import AlgorithmProject

from app.template.models import CodeTemplate, PublicEnum, TemplateSourceEnum, TemplateStatusEnum, TemplateTypeEnum


LOG = logging.getLogger(__name__)


def init_template():
    """代码模板初始化"""
    with sqlalchemy_session() as session:
        templates = session.query(CodeTemplate).filter().all()
        if not templates:
            template0 = CodeTemplate(
                id="1",
                name="yolov5",
                path=config.PRECODE_DIR + "/pytorch-1.7.1-yolov5",
                description="pytorch-1.7.1-yolov5模板",
                framework_id="1",

                type=TemplateTypeEnum.Algorithm,
                source=TemplateSourceEnum.BuildIn,
                is_public=PublicEnum.Public,
                version="v1.0",
            )
            session.add(template0)
            session.flush()
            LOG.info("template {}  created ! ".format(template0.name))

            template0 = CodeTemplate(
                id="2",
                name="demo",
                path=config.PRECODE_DIR + "/pytorch-demo",
                description="pytorch测试demo模板",
                framework_id="1",

                type=TemplateTypeEnum.Algorithm,
                source=TemplateSourceEnum.BuildIn,
                is_public=PublicEnum.Public,
                version="v1.0",
            )
            session.add(template0)
            session.flush()
            LOG.info("template {}  created ! ".format(template0.name))

            template0 = CodeTemplate(
                id="3",
                name="demo",
                path=config.PRECODE_DIR + "/tensorflow-demo",
                description="tensorflow测试demo模板",
                framework_id="2",

                type=TemplateTypeEnum.Algorithm,
                source=TemplateSourceEnum.BuildIn,
                is_public=PublicEnum.Public,
                version="v1.0",
            )
            session.add(template0)
            session.flush()
            LOG.info("template {}  created ! ".format(template0.name))


def list_template_service(framework_id=None, ttype=TemplateTypeEnum.Algorithm):
    """代码模板"""
    with sqlalchemy_session() as session:
        templates = session.query(CodeTemplate).filter(CodeTemplate.status == TemplateStatusEnum.Enable)
        if framework_id:
            templates = templates.filter(CodeTemplate.framework_id == framework_id)
        if ttype:
            templates = templates.filter(CodeTemplate.type == ttype)
        templates = templates.order_by(desc(CodeTemplate.id)).all()
        return templates


def get_template_by_id(id):
    """获取模版文件"""
    with sqlalchemy_session() as session:
        tm = session.query(CodeTemplate).filter(CodeTemplate.id == id).first()
        if not tm:
            raise NotFoundException(gettext("can not get code template"))
        return tm


def list_templates_admin(space_id, name=""):
    """
    获取模板列表
    """
    require_platform_admin()
    with sqlalchemy_session() as session:
        filter_params = {
            # 项目组ID暂不做业务处理, 暂时去掉处理逻辑20220509
            # "or_params": [
            #     ComponentModel.space_id == space_id,
            #     ComponentModel.space_id == "",
            # ],
            "and_params": []
        }
        if name:
            filter_params["and_params"].append(CodeTemplate.name.ilike("%{}%".format(name.replace("%", "\%"))))

        templates = session.query(CodeTemplate).filter(
            and_(*filter_params["and_params"]),
            # or_(*filter_params["or_params"])
        )
        templates = templates.order_by(CodeTemplate.created_at.desc()).all()
        # if not templates:
        #     raise NotFoundException(gettext("No tempaltes found"))
    p = PaginationHandler(templates)

    return p


def check_template_exists_by_name(name):
    with sqlalchemy_session() as session:
        template = (
            session.query(CodeTemplate)
            .filter(
                CodeTemplate.name == name,
            )
            .first()
        )
        return True if template else False


def get_template_storage_path(upload_id, ttype):
    """
    获取模板代码存放路径
    """
    # 确认模板代码的存放路径
    space_name = g.space.name
    base_path = config.CODE_TEMPLATE_BASE_PATH
    cpath = file_storage.join(base_path, ttype, space_name)

    file_storage.makedirs(cpath, ignore_errors=True)
    # 处理模板文件
    file_obj = confirm_frontend_upload_file(upload_id, cpath)

    # 解压模板代码
    zip_file = file_storage.join(cpath, file_obj.filename)
    path = Path(r"{}".format(file_obj.filename)).stem
    file_storage.unpack(zip_file, extract_dir=file_storage.join(cpath, path))
    file_storage.delete(zip_file, is_file=True)
    return file_storage.join(cpath, path)


def create_template_admin(space_id, template_data):
    """
    function: 创建模板
    """
    require_platform_admin()
    with sqlalchemy_session() as session:
        name = template_data.get("name")
        if check_template_exists_by_name(name):
            raise ConflictException(gettext("component with name {} already exists").format(name))
        cpath = get_template_storage_path(template_data.get("file_id"), template_data.get('type'))

        template = CodeTemplate(
            name=name,
            path=cpath,
            status=template_data.get("status"),
            description=template_data.get("description"),
            framework_id=template_data.get("framework_id"),

            content=template_data.get("content"),
            type=template_data.get("type"),
            source=TemplateSourceEnum.Customize,
            is_public=PublicEnum.Protect,
            version=template_data.get("version", "").lower(),
            file_id=template_data.get("file_id"),
            space_id=space_id,
            user_id=template_data.get("user_id"),
            username=template_data.get("user_name"),
        )
        session.add(template)
        session.flush()

        LOG.info("{} template record created ! ".format(template.name))
        return {}, 201


def get_template_admin(space_id, template_id):
    """
    获取模板详情
    """
    require_platform_admin()
    with sqlalchemy_session() as session:
        template = session.query(CodeTemplate).filter(
            CodeTemplate.id == template_id,
        ).first()
        if template and template.path:
            file_info = {
                "name": file_storage.basename(template.path),
                "url": gen_download_file_url(template.path)
            }
            setattr(template, "file_info", file_info)
        return template


def save_template_admin(space_id, template_id, template_data):
    """
    更新组件信息
    """
    require_platform_admin()
    template = get_template_admin(space_id, template_id)

    if not template:
        raise NotFoundException(gettext("template with id {} does not exists".format(template_id)))
    # 内置模板禁止更改
    if template.type == TemplateSourceEnum.BuildIn:
        raise ForbiddenException(gettext("Built-in template is not allowed to be modified"))
    with sqlalchemy_session() as session:
        if template_data.get("name"):
            if template_data.get("name") != template.name:
                if check_template_exists_by_name(template_data.get("name")):
                    raise ConflictException(gettext("template with name {} already exists").format(template_data.get("name")))
            template.name = template_data.get("name")
        if template_data.get("version"):
            template.version = template_data.get("version")
        # file_id 处理
        if template_data.get("file_id"):
            if template_data.get("file_id") != template.file_id:
                cpath = get_template_storage_path(template_data.get("file_id"), template.type)
                template.path = cpath
                template.file_id = template_data.get("file_id")
        # 适配描述信息清空操作
        template.description = template_data.get("description", "")
        template.status = template_data.get("status")
        session.add(template)
        session.flush()

    return {}, 200


def manage_template_admin(space_id, template_id, manage_params):
    """
    模板上下线设置
    """
    require_platform_admin()
    template = get_template_admin(space_id, template_id)

    if not template:
        raise NotFoundException(gettext("template with id {} does not exists".format(template_id)))

    # 内置模板禁止更改
    if template.source == TemplateSourceEnum.BuildIn:
        raise ForbiddenException(gettext("Built-in template is not allowed to be modified"))

    # 管理操作解析
    action = ""
    value = ""
    if manage_params["action"] == "status":
        action = "status"
        if manage_params["value"] == "0":
            value = TemplateStatusEnum.Unable
        if manage_params["value"] == "1":
            value = TemplateStatusEnum.Enable

    with sqlalchemy_session() as session:
        setattr(template, action, value)
        session.add(template)
        session.flush()
    return {}, 200


def delete_template_admin(space_id, template_id):
    """
    模板删除
    """
    require_platform_admin()
    template = get_template_admin(space_id, template_id)

    if not template:
        raise NotFoundException(gettext("template with id {} does not exists".format(template_id)))
    # 内置模板禁止更改
    if template.source == TemplateSourceEnum.BuildIn:
        raise ForbiddenException(gettext("Built-in template is not allowed to be deleted"))

    with sqlalchemy_session() as session:
        # 删除模板时检查当前模板是否有算法项目在使用
        algorithm = session.query(AlgorithmProject).filter(AlgorithmProject.template_id == template_id).first()
        if algorithm:
            raise ForbiddenException(gettext("the template is using by algorithm {}".format(algorithm.name)))
        template.delete()
        session.add(template)

    return (), 200
