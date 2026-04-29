import base64
import datetime
import difflib
import json
import logging
import os
import re
import shutil
import xml.etree.ElementTree as ET
from uuid import uuid4
from xml.dom import minidom
from xml.dom.minidom import Document

import requests
from PIL import Image
from flask import g
from flask_babel import lazy_gettext as gettext
from orderedset import OrderedSet
from sqlalchemy import func, distinct, or_, and_

from app.annotation.models import AnnotationFilesModel, AnnotationLabelsModel, TaskTypeEnum, TaskStatusEnum
from app.annotation.models import AnnotationTaskModel
from app.annotation.schema import (
    AnnotationFilesSchema,
    AnnotationLabelsSchema,
    WorkersSchema,
    AnnotationFilesInfoSchema,
)
from app.back_task.back_task import put_back_func
from app.config.common import config
from app.datasets.models import DataSetModel, LabelFormatTypeEnum, DatasetTypeEnum
from app.dataspace.models import DataWorkSpaceModel
from app.dataspace.service import list_data_workspace_file, gen_workspace_file_detail
from app.permission.models import Permission
from app.role.models import RolePermission
from app.space.models import SpaceUserRelationship
from app.storage.database import sqlalchemy_session
from app.user.models import USER_PLATFORM_ADMIN
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException, ForbiddenException
from app.utils.common import PaginationHandler
from app.utils.file_storage import path_hijack
from app.utils.image_tools import (
    convert_tif2jpg,
    DataTypeEnum,
    image_annotation_normalize,
    batch_async_cp_file_only,
    calculate_graphics_area,
    convert_pic_thumbnail,
)

LOG = logging.getLogger(__name__)

DFS_URL = "https://ultralytics.com/assets"


def put_other_picture(back_files_list, annotation_task_id):
    def do():
        save_pic_bulk(back_files_list, annotation_task_id)

    return do


def list_annotation_task_simple(space_id, data_workspace_id, user_id, task_type):
    """
    获取简单的标注任务列表(用于工作台)
    """
    with sqlalchemy_session() as session:
        # 筛选单人/多人/所有标注任务 在这里展示所有单人任务+自己的协作任务(子任务)/管理员看所有任务(协作任务为父任务)
        annotation_tasks_base = session.query(AnnotationTaskModel).filter(
            AnnotationTaskModel.space_id == space_id, AnnotationTaskModel.data_workspace_id == data_workspace_id
        )

        annotation_tasks1 = annotation_tasks_base.filter(AnnotationTaskModel.task_type == TaskTypeEnum.ALONE)
        if check_manage_permission():
            # 管理员
            annotation_tasks2 = annotation_tasks_base.filter(
                AnnotationTaskModel.task_type == TaskTypeEnum.COLLABORATION,
                or_(
                    AnnotationTaskModel.parent_annotation_task_id.is_(None),
                    AnnotationTaskModel.parent_annotation_task_id == "",
                ),
            )
        else:
            # 单人任务+协作任务用户自己的任务 管理员降级
            annotation_tasks2 = annotation_tasks_base.filter(
                AnnotationTaskModel.task_type == TaskTypeEnum.COLLABORATION,
                AnnotationTaskModel.user_id == user_id,
                AnnotationTaskModel.parent_annotation_task_id.isnot(None),
                AnnotationTaskModel.parent_annotation_task_id != "",
            )

        annotation_tasks = annotation_tasks1.union(annotation_tasks2)
        if task_type:
            annotation_tasks = annotation_tasks.filter(AnnotationTaskModel.task_type == task_type)
        annotation_tasks = annotation_tasks.order_by(AnnotationTaskModel.updated_at.desc()).all()

        return annotation_tasks


def list_annotation_task(space_id, data_workspace_id, user_id, task_type):
    """
    获取标注任务列表，会返回标注任务的详细信息
    """
    with sqlalchemy_session() as session:
        # 筛选单人/多人/所有标注任务
        annotation_tasks = session.query(AnnotationTaskModel).filter(
            AnnotationTaskModel.space_id == space_id, AnnotationTaskModel.data_workspace_id == data_workspace_id,
        )
        if task_type:
            annotation_tasks = annotation_tasks.filter(AnnotationTaskModel.task_type == task_type)
        annotation_tasks = annotation_tasks.order_by(AnnotationTaskModel.updated_at.desc()).all()

        for annotation_task in annotation_tasks:
            # 多人标注任务且为父任务，查询子任务工作量--> 父任务完成度，同时更新父子任务完成度
            if annotation_task.task_type == TaskTypeEnum.COLLABORATION and (
                annotation_task.parent_annotation_task_id is None or annotation_task.parent_annotation_task_id == ""
            ):
                # 查询子任务id
                annotation_tasks_child_list = (
                    session.query(
                        AnnotationTaskModel.id,
                        AnnotationTaskModel.user_id,
                        AnnotationTaskModel.user_name,
                        func.count(AnnotationFilesModel.id).label("total"),
                        func.sum(func.if_(AnnotationFilesModel.marked.is_(True), 1, 0)).label("annotated"),
                    )
                    .join(AnnotationFilesModel, AnnotationTaskModel.id == AnnotationFilesModel.annotation_task_id)
                    .filter(AnnotationTaskModel.parent_annotation_task_id == annotation_task.id)
                    .group_by(AnnotationTaskModel.id, AnnotationTaskModel.user_id, AnnotationTaskModel.user_name)
                    .all()
                )
                workers = []
                annotated = 0
                total = 0
                for annotation_tasks_child in annotation_tasks_child_list:
                    use_dic = dict(
                        id=annotation_tasks_child[1],
                        username=annotation_tasks_child[2],
                        total=int(annotation_tasks_child[3]),
                        annotated=int(annotation_tasks_child[4]),
                    )
                    annotated += int(annotation_tasks_child[4])
                    total += int(annotation_tasks_child[3])
                    workers.append(use_dic)
                    # 更新工作者视图下的任务完成度
                    annotation_tasks_child_task = (
                        session.query(AnnotationTaskModel)
                        .filter(AnnotationTaskModel.id == annotation_tasks_child[0])
                        .first()
                    )
                    annotation_tasks_child_task.total = annotation_tasks_child[3]
                    annotation_tasks_child_task.annotated = annotation_tasks_child[4]
                    session.add(annotation_tasks_child_task)

                # 更新管理员视图下的任务完成度
                annotation_task.workers = workers
                annotation_task.annotated = annotated
                annotation_task.total = total
            else:
                count = (
                    session.query(AnnotationFilesModel)
                    .filter(
                        AnnotationFilesModel.marked.is_(True),
                        AnnotationFilesModel.annotation_task_id == annotation_task.id,
                    )
                    .count()
                )
                annotation_task.annotated = count
            session.add(annotation_task)
        session.flush()
    return annotation_tasks


def list_multi_annotation(space_id, user_id, name, search_mode):
    """
    获取多人标注任务列表 跨workspace工作区
    """
    with sqlalchemy_session() as session:
        # 有名称和搜索类型
        multi_annotation_task_base = (
            session.query(
                AnnotationTaskModel.id,
                AnnotationTaskModel.name,
                AnnotationTaskModel.data_workspace_id,
                AnnotationTaskModel.user_name,
                AnnotationTaskModel.task_type,
                AnnotationTaskModel.manager,
                AnnotationTaskModel.workers,
                AnnotationTaskModel.updated_at,
                DataWorkSpaceModel.name.label("workspace_name"),
            )
            .filter(
                AnnotationTaskModel.space_id == space_id,
                AnnotationTaskModel.task_type == TaskTypeEnum.COLLABORATION,
                AnnotationTaskModel.deleted.is_(False),
            )
            .join(DataWorkSpaceModel, AnnotationTaskModel.data_workspace_id == DataWorkSpaceModel.id)
        )

        if check_manage_permission():
            # 管理员
            multi_annotation_task = multi_annotation_task_base.filter(
                or_(
                    AnnotationTaskModel.parent_annotation_task_id.is_(None),
                    AnnotationTaskModel.parent_annotation_task_id == "",
                ),
            )
        else:
            # 单人任务+协作任务用户自己的任务 管理员降级
            multi_annotation_task = multi_annotation_task_base.filter(
                AnnotationTaskModel.user_id == user_id,
                AnnotationTaskModel.parent_annotation_task_id.isnot(None),
                AnnotationTaskModel.parent_annotation_task_id != "",
            )

        if name and search_mode:
            if search_mode == "like":
                multi_annotation_task = multi_annotation_task.filter(
                    AnnotationTaskModel.name.ilike("%{}%".format(name.replace("%", "\%")))
                )

            else:
                multi_annotation_task = multi_annotation_task.filter(AnnotationTaskModel.name == name)

        multi_annotation_task = multi_annotation_task.order_by(AnnotationTaskModel.updated_at.desc())

        q = PaginationHandler(multi_annotation_task)
        return q


def get_annotation_child_task(space_id, annotation_task_id):
    with sqlalchemy_session() as session:
        annotation_child_ids = (
            session.query(AnnotationTaskModel.id)
            .filter(
                AnnotationTaskModel.space_id == space_id,
                or_(
                    AnnotationTaskModel.id == annotation_task_id,
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                ),
            )
            .all()
        )

        return [id[0] for id in annotation_child_ids]


def get_annotation_task_by_id(space_id, annotation_task_id):
    with sqlalchemy_session() as session:
        annotation_task = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.space_id == space_id, AnnotationTaskModel.id == annotation_task_id,)
            .first()
        )
        if not annotation_task:
            raise BadRequestException(gettext("no annotation task {} found").format(annotation_task_id))
    return annotation_task


def get_annotation_sub_task_by_id(space_id, annotation_task_id):
    with sqlalchemy_session() as session:
        annotation_tasks_child_list = (
            session.query(
                AnnotationTaskModel.id,
                AnnotationTaskModel.user_id,
                AnnotationTaskModel.user_name,
                func.count(AnnotationFilesModel.id).label("total"),
                func.sum(func.if_(AnnotationFilesModel.marked.is_(True), 1, 0)).label("annotated"),
            )
            .join(AnnotationFilesModel, AnnotationTaskModel.id == AnnotationFilesModel.annotation_task_id)
            .filter(AnnotationFilesModel.deleted.is_(False))
            .filter(
                or_(
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                    AnnotationTaskModel.id == annotation_task_id,
                )
            )
            .filter(
                AnnotationTaskModel.parent_annotation_task_id.isnot(None),
                AnnotationTaskModel.parent_annotation_task_id != "",
            )
            .group_by(AnnotationTaskModel.id, AnnotationTaskModel.user_id, AnnotationTaskModel.user_name)
            .all()
        )
        if not annotation_tasks_child_list:
            raise BadRequestException(gettext("no annotation sub task {} found").format(annotation_task_id))
    return annotation_tasks_child_list


def get_annotation_task_detail(space_id, annotation_task_id):
    """
    获取标注任务详情
    """
    annotation_task_detail = get_annotation_task_by_id(space_id, annotation_task_id)
    # 协作任务，且为父任务
    # annotation_task_ids = []
    if annotation_task_detail.task_type == TaskTypeEnum.COLLABORATION and (
        annotation_task_detail.parent_annotation_task_id is None
        or annotation_task_detail.parent_annotation_task_id == ""
    ):
        # 查询子任务id
        annotation_tasks_child_list = get_annotation_sub_task_by_id(space_id, annotation_task_id)
        workers = []
        annotated = 0
        total = 0
        for annotation_tasks_child in annotation_tasks_child_list:
            use_dic = dict(
                id=annotation_tasks_child[1],
                username=annotation_tasks_child[2],
                total=int(annotation_tasks_child[3]),
                annotated=int(annotation_tasks_child[4]),
            )
            annotated += int(annotation_tasks_child[4])
            total += int(annotation_tasks_child[3])
            workers.append(use_dic)
            # annotation_task_ids.append(annotation_tasks_child[0])
            # 更新工作者视图下的任务完成度

            annotation_tasks_child_task = get_annotation_task_by_id(space_id, annotation_tasks_child[0])
            annotation_tasks_child_task.total = annotation_tasks_child[3]
            annotation_tasks_child_task.annotated = annotation_tasks_child[4]
            update_annotation_task(annotation_tasks_child_task)

        # 更新管理员视图下的任务完成度
        annotation_task_detail.workers = workers
        annotation_task_detail.annotated = annotated
        annotation_task_detail.total = total
    else:
        marked, count = get_annotation_picture_marked(annotation_task_detail.id)
        annotation_task_detail.annotated = marked
        annotation_task_detail.total = count
    update_annotation_task(annotation_task_detail)

    return annotation_task_detail


def create_annotation_task(annotation_task: AnnotationTaskModel, workspace: DataWorkSpaceModel):
    """
    创建标注任务 多人&单人
    """
    with sqlalchemy_session() as session:
        # 扫描source文件夹，过滤隐藏文件、文件夹、非此任务数据类型的其他文件，由于拷贝文件到nfs,会出现一个 '._*****'开头的隐藏文件
        eligibility_files_list = listdir_nohidden(annotation_task, workspace)
        if not eligibility_files_list:
            raise BadRequestException(
                gettext("the file of this data type {} does not exist").format(annotation_task.data_type)
            )
        # 先将task 存到数据库
        # 同一命名空间下及工作台下,名字不能相同
        annotation_task_temp = (
            session.query(AnnotationTaskModel)
            .filter(
                AnnotationTaskModel.name == annotation_task.name,
                AnnotationTaskModel.space_id == annotation_task.space_id,
                AnnotationTaskModel.data_workspace_id == annotation_task.data_workspace_id,
            )
            .first()
        )
        if annotation_task_temp:
            raise ConflictException(gettext("annotation task with name {} already exists").format(annotation_task.name))

        # 默认任务文件数为工作台下的合规文件数
        annotation_task.total = len(eligibility_files_list)
        session.add(annotation_task)
        # 查看是否是协同任务（协同任务且没有被分配）,非协同的都为单人任务 记录任务
        if annotation_task.task_type == TaskTypeEnum.COLLABORATION and (
            annotation_task.parent_annotation_task_id is None or annotation_task.parent_annotation_task_id == ""
        ):

            # 去重
            user_dic = {}
            for workerschema in annotation_task.workers:
                user = WorkersSchema().dump(workerschema).data
                user_id = user.get("id")
                user_name = user.get("username")
                user_dic[user_id] = user_name

            # 验证用户权限
            for user_id, user_name in user_dic.items():
                space_user = (
                    session.query(SpaceUserRelationship)
                    .filter(
                        SpaceUserRelationship.space_id == annotation_task.space_id,
                        SpaceUserRelationship.user_id == user_id,
                    )
                    .first()
                )
                if not space_user:
                    raise ForbiddenException(
                        gettext("space {} user {} has no role").format(annotation_task.space_id, user_name)
                    )

            people_number = len(user_dic.keys())
            # 每人分配数量(均分)
            per_people_picture_num = len(eligibility_files_list) // people_number

            # 为参与者分配标注对象
            n = 0
            # 为用户分配任务
            workers = [{"id": key, "username": values} for key, values in user_dic.items()]
            annotation_task.workers = workers
            # 取余 分配给用户
            remain_picture_num = int(len(eligibility_files_list) % people_number)

            remain_file_list = eligibility_files_list[-int(remain_picture_num) :] if remain_picture_num != 0 else []

            for user_id, user_name in user_dic.items():
                # 为每个人添加标注任务
                annotation_task_child = AnnotationTaskModel(
                    id=str(uuid4()),
                    source_path=annotation_task.source_path,
                    name=annotation_task.name,
                    data_type=annotation_task.data_type,
                    annotation_type=annotation_task.annotation_type,
                    task_type=annotation_task.task_type,
                    status=TaskStatusEnum.SUCCESS,
                    manager=annotation_task.manager,
                    workers=workers,
                    data_workspace_id=annotation_task.data_workspace_id,
                    parent_annotation_task_id=annotation_task.id,
                    user_id=user_id,
                    user_name=user_name,
                    space_id=annotation_task.space_id,
                )
                # 为每个人分配任务资源
                eligibility_files_child = eligibility_files_list[
                    n * per_people_picture_num : min((n + 1) * per_people_picture_num, len(eligibility_files_list))
                ]
                if remain_file_list:
                    eligibility_files_child.append(remain_file_list.pop())
                annotation_task_child.total = len(eligibility_files_child)
                n += 1
                if len(eligibility_files_child) > 1000:
                    back_files_list = eligibility_files_list[1000:]
                    put_back_func(put_other_picture(back_files_list, annotation_task_child))
                    eligibility_files_child = eligibility_files_list[:1000]
                save_pic_bulk(eligibility_files_child, annotation_task_child)
                session.add(annotation_task_child)

        else:
            # 存入所有的图片
            # 如果picture数量大于1000就就需要后台任务跑
            if len(eligibility_files_list) > 1000:
                back_files_list = eligibility_files_list[1000:]
                put_back_func(put_other_picture(back_files_list, annotation_task))
                eligibility_files_list = eligibility_files_list[:1000]
            save_pic_bulk(eligibility_files_list, annotation_task)
        session.add(annotation_task)
        # 父子任务一起提交
        session.flush()

    return annotation_task


def get_workspace(space_id, data_workspace_id):
    with sqlalchemy_session() as session:
        workspace = (
            session.query(DataWorkSpaceModel)
            .filter(DataWorkSpaceModel.space_id == space_id, DataWorkSpaceModel.id == data_workspace_id)
            .first()
        )
        if not workspace:
            raise BadRequestException(gettext("data_workspace_id {} dosen't exist").format(data_workspace_id))
    return workspace


def create_annotation_task_tags(space_id, annotation_task_id, user_name, annotation_tags_schema):
    with sqlalchemy_session() as session:
        # 同一任务资源下,名字不能相同
        name = annotation_tags_schema.get("name").replace(",", "，")
        annotation_task = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.id == annotation_task_id, AnnotationTaskModel.space_id == space_id)
            .first()
        )
        if not annotation_task:
            raise NotFoundException("the labeling task was not found")
        label_used = [] if annotation_task.label_used is None else annotation_task.label_used.get("labels", [])
        # 去重有序
        labels = list(OrderedSet(label_used))
        if name in labels:
            raise ConflictException(gettext("annotation label with name {} already exists").format(name))

        labels.append(name)
        annotation_task.label_used = {"labels": labels}
        session.add(annotation_task)
        # 是否为合作任务
        if annotation_task.task_type == TaskTypeEnum.COLLABORATION:
            # 1.2更新子任务
            annotation_sub_task = (
                session.query(AnnotationTaskModel)
                .filter(
                    AnnotationTaskModel.space_id == space_id,
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                )
                .all()
            )
            for sub_task in annotation_sub_task:
                # 与父任务label_used 保持一致
                sub_task.label_used = annotation_task.label_used
                session.add(sub_task)

        session.flush()
    return annotation_task


def delete_annotation_task_tags(space_id, annotation_task_id, user_name, labels, force):
    """
    删除任务内标签
    """
    with sqlalchemy_session() as session:
        labels_set = set(labels.split(","))

        # 单人任务。多人任务管理员更新标签同步至子任务，管理员删除标签 范围扩充至子任务标签 并删除子任务已标注信息
        annotation_task_tags = (
            session.query(distinct(AnnotationLabelsModel.name))
            .join(AnnotationTaskModel, AnnotationTaskModel.id == AnnotationLabelsModel.annotation_task_id)
            .filter(
                AnnotationTaskModel.space_id == space_id,
                or_(
                    AnnotationTaskModel.id == annotation_task_id,
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                ),
            )
            .all()
        )

        annotation_task_tags_set = {tag[0] for tag in annotation_task_tags}
        delete_quote_tag_set = annotation_task_tags_set & labels_set

        # 删除标签 1,任务中记录的标签 2, 已用户标注的标签(删标注)
        # 1.1父任务
        annotation_task = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.space_id == space_id, AnnotationTaskModel.id == annotation_task_id)
            .first()
        )

        if not annotation_task:
            raise BadRequestException(gettext("workspace annotation task not found"))

        # 已被引用的标签给出警示信息
        if delete_quote_tag_set and force != "True":
            # 需要返回标签引用的图片数，让用户确认是否继续删除
            return {"data": list(delete_quote_tag_set), "Warning": "These tags are already used by pictures"}, 200

        label_used = annotation_task.label_used
        old_labels = label_used.get("labels")
        new_labels = list(OrderedSet(old_labels) - OrderedSet(labels_set))
        annotation_task.label_used = {"labels": new_labels}
        session.add(annotation_task)

        delete_labels_task_ids = [annotation_task_id]
        # 是否为合作任务
        if annotation_task.task_type == TaskTypeEnum.COLLABORATION:
            # 1.2更新子任务
            annotation_sub_task = (
                session.query(AnnotationTaskModel)
                .filter(
                    AnnotationTaskModel.space_id == space_id,
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                )
                .all()
            )

            for sub_task in annotation_sub_task:
                # 与父任务label_used 保持一致
                sub_task.label_used = annotation_task.label_used
                delete_labels_task_ids.append(sub_task.id)
                session.add(sub_task)

        # 2，删除标注信息
        annotation_label_tags = (
            session.query(AnnotationLabelsModel)
            .filter(
                AnnotationLabelsModel.annotation_task_id.in_(delete_labels_task_ids),
                AnnotationLabelsModel.name.in_(list(delete_quote_tag_set)),
            )
            .all()
        )
        for label in annotation_label_tags:
            label.delete()
        session.flush()

    return {}, 200


def save_pic_bulk(back_files_list, annotation_task: AnnotationTaskModel):
    n = 10000 if len(back_files_list) > 10000 else 1000
    with sqlalchemy_session() as session:
        for chunk in range(0, len(back_files_list), n):
            tmps = [
                dict(
                    id=str(uuid4()),
                    name=back_files_list[i].get("filename"),
                    path=back_files_list[i].get("filepath"),
                    thumbnail_path=back_files_list[i].get("thumbnail_path"),
                    index=i + 1,
                    annotation_task_id=annotation_task.id,
                )
                for i in range(chunk, min(chunk + n, len(back_files_list)))
            ]
            session.bulk_insert_mappings(AnnotationFilesModel, tmps)


def get_average_accuracy(annotation_id):
    with sqlalchemy_session() as session:
        average_accuracy = session.query(func.avg(AnnotationFilesModel.accuracy)).filter(
            AnnotationFilesModel.identified == "True", AnnotationFilesModel.annotation_task_id == annotation_id
        )
        return average_accuracy


def get_annotation_task(space_id, annotation_id, user_id):
    with sqlalchemy_session() as session:
        annotation = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.space_id == space_id, AnnotationTaskModel.user_id == user_id)
            .first()
        )

        count = (
            session.query(AnnotationFilesModel)
            .filter(AnnotationFilesModel.marked == "True", AnnotationFilesModel.annotation_task_id == annotation_id)
            .count()
        )
        annotation.annotated = count
        annotation.average_accuracy = get_average_accuracy(annotation_id)
        session.add(annotation)
        return annotation


def get_tags_annotation(space_id, tag_id):
    with sqlalchemy_session() as session:
        annotation_tag = session.query(AnnotationLabelsModel).filter(AnnotationLabelsModel.id == tag_id).first()

        return annotation_tag


def delete_annotation_task(space_id, annotation_task_id, user_name):
    """
    删除数据集 单个标注任务&多任务下的所有标注任务
    """
    with sqlalchemy_session() as session:
        annotation_task_list = (
            session.query(AnnotationTaskModel)
            .filter(
                AnnotationTaskModel.space_id == space_id,
                or_(
                    AnnotationTaskModel.id == annotation_task_id,
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                ),
            )
            .all()
        )

        for annotation_task in annotation_task_list:
            # 协作任务管理员鉴权
            if annotation_task.task_type == TaskTypeEnum.COLLABORATION and not check_manage_permission():
                raise BadRequestException(gettext("no permission to operate this task"))

            # 删除标注任务
            annotation_task.delete()
            pictrues = (
                session.query(AnnotationFilesModel)
                .filter(AnnotationFilesModel.annotation_task_id == annotation_task_id)
                .all()
            )
            # 删除任务下的所有的图片(逻辑删，图片实际清除在销毁工作台时清除)
            for picture in pictrues:
                picture.delete()
        session.flush()

    return {}, 200


def get_annotation_count(task_id):
    with sqlalchemy_session() as session:
        annotated_count = (
            session.query(AnnotationLabelsModel).filter(AnnotationLabelsModel.annotation_task_id == task_id).count()
        )

    return annotated_count


def get_sub_annotation_all(space_id, data_workspace_id, annotation_task_id):
    with sqlalchemy_session() as session:
        annotation_task_sub_list = (
            session.query(AnnotationTaskModel)
            .filter(
                AnnotationTaskModel.space_id == space_id,
                AnnotationTaskModel.data_workspace_id == data_workspace_id,
                AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
            )
            .all()
        )
    return annotation_task_sub_list


def get_annotation_picture_list(task_id, names=None):
    with sqlalchemy_session() as session:
        annotation_picture_list_obj = session.query(AnnotationFilesModel).filter(
            AnnotationFilesModel.annotation_task_id == task_id
        )
        if names:
            annotation_picture_list_obj = annotation_picture_list_obj.filter(AnnotationFilesModel.name.in_(names))
        annotation_picture_list = annotation_picture_list_obj.all()

    return annotation_picture_list


def get_annotation_picture_marked(task_id):
    with sqlalchemy_session() as session:
        annotation_picture_list_obj = session.query(AnnotationFilesModel).filter(
            AnnotationFilesModel.annotation_task_id == task_id
        )
        marked = annotation_picture_list_obj.filter(AnnotationFilesModel.marked.is_(True)).count()
        count = annotation_picture_list_obj.count()

    return marked, count


def delete_annotation_label(picture):
    with sqlalchemy_session() as session:
        # 移除图片的标注信息
        annotation_label_remove_list = (
            session.query(AnnotationLabelsModel)
            .filter(
                AnnotationLabelsModel.annotation_task_id == picture.annotation_task_id,
                AnnotationLabelsModel.annotation_file_id == picture.id,
            )
            .all()
        )
        for label in annotation_label_remove_list:
            label.delete()


def delete_annotation_label_by_picure(annotation_task_id, picture_id):
    with sqlalchemy_session() as session:
        # 移除图片的标注信息
        annotation_label_remove_list = (
            session.query(AnnotationLabelsModel)
            .filter(
                AnnotationLabelsModel.annotation_task_id == annotation_task_id,
                AnnotationLabelsModel.annotation_file_id == picture_id,
            )
            .all()
        )
        for label in annotation_label_remove_list:
            label.delete()


def delete_annotation_picure(picture_id):
    with sqlalchemy_session() as session:
        # 移除图片的标注信息
        annotation_label_remove = (
            session.query(AnnotationFilesModel).filter(AnnotationFilesModel.id == picture_id,).first()
        )
        annotation_label_remove.delete()


def add_model(model):
    with sqlalchemy_session() as session:
        session.add(model)
        session.flush()


def synchronize_dataspace_annotation(space_id, annotation_task_id, data_workspace_id):
    """
    同步工作台数据
    """
    # 获取任务详情
    annotation_task = get_annotation_task_detail(space_id, annotation_task_id)

    # 获取数据工作区
    data_workspace = get_workspace(space_id, data_workspace_id)

    # 获取工作台下所有和标注数据类型一致的文件
    eligibility_files_list = listdir_nohidden(annotation_task, data_workspace)
    eligibility_files_dic = {file["filename"]: file for file in eligibility_files_list}
    file_name_set = set(eligibility_files_dic.keys())

    # 总的文件数和每子任务的文件数
    total_files_set = set()
    user_files = {}
    if annotation_task.task_type == TaskTypeEnum.COLLABORATION:
        # 协作任务
        annotation_task_sub_list = get_sub_annotation_all(space_id, data_workspace_id, annotation_task_id)
        for annotation_task_sub in annotation_task_sub_list:
            # 子任务文件数
            annotation_picture_list = get_annotation_picture_list(annotation_task_sub.id)
            user_picture_set = {picture.name for picture in annotation_picture_list}
            user_files[annotation_task_sub.id] = user_picture_set
            total_files_set.update(user_picture_set)
    else:
        # 单人任务
        annotation_picture_list = get_annotation_picture_list(annotation_task.id)
        user_picture_set = {picture.name for picture in annotation_picture_list}
        user_files[annotation_task.id] = user_picture_set
        total_files_set.update(user_picture_set)

    # 区分新的文件和移除掉的文件
    add_file_set = file_name_set - total_files_set
    remove_file_set = total_files_set - file_name_set

    add_file_list = list(add_file_set)
    file_count = len(add_file_list)

    # 多人父任务，单人任务
    workers = annotation_task.workers
    people_number = 1 if len(workers) == 0 else len(workers)
    # 每人分配数量(均分)
    per_people_picture_num = file_count // people_number
    # 取余 分配给用户
    remain_picture_num = int(file_count % people_number)
    remain_file_list = add_file_list[-int(remain_picture_num) :] if remain_picture_num != 0 else []

    # 父任务总量和标注数量，记录子任务、父任务图片总数总数和标注数量，
    total = 0
    annotated = 0
    new_workers = {user["id"]: user for user in workers}
    n = 0
    # 这里包含单人任务和协同任务
    for task_sub_id, user_picture_set in user_files.items():
        # 新增新加入的文件
        if add_file_list:
            # 均分策略，新增的文件均分给用户。
            add_file_child = add_file_list[
                n * per_people_picture_num : min((n + 1) * per_people_picture_num, len(add_file_list))
            ]
            n += 1
            if remain_file_list:
                add_file_child.append(remain_file_list.pop())

            # 记录原始文件索引
            index = len(user_picture_set)
            for file_name in add_file_child:
                add_annotation_picture = AnnotationFilesModel(
                    id=str(uuid4()),
                    name=file_name,
                    path=eligibility_files_dic[file_name].get("filepath"),
                    thumbnail_path=eligibility_files_dic[file_name].get("thumbnail_path"),
                    index=index + 1,
                    annotation_task_id=task_sub_id,
                )
                add_model(add_annotation_picture)

        # 清除缺失文件
        user_remove_picture = user_picture_set & remove_file_set
        if user_remove_picture:
            annotation_picture_remove_list = get_annotation_picture_list(
                task_id=task_sub_id, names=list(user_remove_picture)
            )
            for picture in annotation_picture_remove_list:
                delete_annotation_label(picture)
                delete_annotation_picure(picture.id)

        # 子任务
        annotation_task_sub = get_annotation_task_detail(space_id, task_sub_id)
        # 子任务资源
        sub_annotated, sub_total = get_annotation_picture_marked(task_sub_id)

        annotation_task_sub.total = sub_total
        annotation_task_sub.annotated = sub_annotated
        if annotation_task_sub.task_type == TaskTypeEnum.COLLABORATION:
            new_workers[annotation_task_sub.user_id]["total"] = sub_total
            new_workers[annotation_task_sub.user_id]["annotated"] = sub_annotated
        total += sub_total
        annotated += sub_annotated

        add_model(annotation_task_sub)

    # 更新父任务信息
    annotation_task.total = total
    annotation_task.annotated = annotated
    annotation_task.workers = list(new_workers.values()) if new_workers else []
    # 更新worker信息
    add_model(annotation_task)

    return annotation_task


def delete_tags_annotation(space_id, annotation_tag_id):
    with sqlalchemy_session() as session:
        annotation_task = get_tags_annotation(space_id, annotation_tag_id)
        annotation_task.delete()
        session.add(annotation_task)
        session.flush()
    return {}, 200


def delete_tags_name_annotation(space_id, annotation_task_id, tags_name, force):
    with sqlalchemy_session() as session:
        tags_name_list = tags_name.split(",")
        # 先获取各标签，图片的引用数量
        annotation_tags_count = (
            session.query(AnnotationLabelsModel.name, func.count(AnnotationLabelsModel.annotation_file_id))
            .filter(
                AnnotationLabelsModel.name.in_(tags_name_list),
                AnnotationLabelsModel.annotation_file_id != "",
                AnnotationLabelsModel.annotation_task_id == annotation_task_id,
            )
            .group_by(AnnotationLabelsModel.name)
            .all()
        )

        tag = True
        check_annotation_tags_count = []
        key_name = ("tag", "count")
        if annotation_tags_count:
            tag = False
            for tags in annotation_tags_count:
                check_annotation_tags_count.append(dict(zip(key_name, tags)))
        # 现判定是不是强制删除
        if force == "True" or tag:
            # 可以批量删除标签
            annotation_tags = session.query(AnnotationLabelsModel).filter(
                AnnotationLabelsModel.name.in_(tags_name_list)
            )
            for tag in annotation_tags:
                tag.delete()
                session.add(tag)
            session.flush()
            return {}, 200
        else:
            # 需要返回标签引用的图片数，让用户确认是否继续删除
            return {"data": check_annotation_tags_count, "Warning": "These tags are already used by pictures"}, 200


def delete_tags_id_annotation(tags_id):
    with sqlalchemy_session() as session:
        annotation_tags = session.query(AnnotationLabelsModel).filter(AnnotationLabelsModel.id.in_(tags_id))
        for tag in annotation_tags:
            tag.delete()
            session.add(tag)
        session.flush()
    return {}, 200


def update_annotation_task(annotation_task):
    with sqlalchemy_session() as session:
        session.add(annotation_task)
        session.flush()
    return annotation_task


# 获取图片列表，由标签搜索得到
def get_annotation_file(
    space_id, annotation_task_id, data_workspace_id, tags, marked, worker, user_id, file_name, search_mode
):

    with sqlalchemy_session() as session:
        tags_list = tags.split(",") if tags else None
        worker_list = worker.split(",") if worker else None

        annotation_task_base = session.query(AnnotationTaskModel).filter(
            AnnotationTaskModel.space_id == space_id, AnnotationTaskModel.data_workspace_id == data_workspace_id,
        )
        annotation_task1 = annotation_task_base.filter(AnnotationTaskModel.id == annotation_task_id)
        if check_manage_permission():
            # 管理员
            annotation_task2 = annotation_task_base.filter(
                AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
            )
        else:
            # 非管理员看单人任务 协作任务自己负责的资源
            annotation_task2 = annotation_task_base.filter(
                AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                AnnotationTaskModel.user_id == user_id,
                AnnotationTaskModel.parent_annotation_task_id.isnot(None),
                AnnotationTaskModel.parent_annotation_task_id != "",
            )

        annotation_task = annotation_task1.union(annotation_task2)
        # 筛选符合要求的标注任务
        if worker_list:
            annotation_task = annotation_task.filter(AnnotationTaskModel.user_name.in_(worker_list))
        if not annotation_task.all():
            return {}, 200

        annotation_task_ids = list({task.id for task in annotation_task})
        # 根据标任务和标注信息 返回图片信息

        annotation_files_obj = session.query(AnnotationFilesModel).filter(
            AnnotationFilesModel.annotation_task_id.in_(annotation_task_ids)
        )
        # 无标签
        if tags_list is None:
            # 有无收藏筛选
            if isinstance(marked, bool):
                annotation_files_obj = annotation_files_obj.filter(AnnotationFilesModel.marked.is_(marked))
        # 有标签
        else:

            annotation_files_obj = annotation_files_obj.join(
                AnnotationLabelsModel, AnnotationLabelsModel.name.in_(tags_list)
            ).filter(
                AnnotationLabelsModel.annotation_file_id == AnnotationFilesModel.id,
                AnnotationLabelsModel.deleted.is_(False),
            )

            # 有无收藏筛选
            if isinstance(marked, bool):
                annotation_files_obj = annotation_files_obj.filter(AnnotationFilesModel.marked.is_(marked))

        # 再根据文件名搜索过滤
        if file_name and search_mode:
            if search_mode == "like":
                annotation_files_obj = annotation_files_obj.filter(
                    AnnotationFilesModel.name.ilike("%{}%".format(file_name.replace("%", "\%")))
                )
            else:
                annotation_files_obj = annotation_files_obj.filter(AnnotationFilesModel.name == file_name)
        # 排序分页
        annotation_files = PaginationHandler(annotation_files_obj.order_by(AnnotationFilesModel.name))

        if not annotation_files:
            raise NotFoundException(
                gettext("annotation files were not found in this annotation task [{}]").format(
                    ",".join(annotation_task_ids)
                )
            )

        datas = []
        for annotation_file in annotation_files.data:
            # 获取缩略图路径
            annotation_file_datas = (
                AnnotationFilesSchema(exclude=("annotation_info", "property")).dump(annotation_file).data
            )
            annotation_file_datas["file_paths"] = gen_workspace_file_detail(
                data_workspace_id, annotation_file.name, disable=True
            )
            tag_list = get_annotation_tag_list(annotation_file.annotation_task_id, annotation_file.id).get("tags")
            # 获取图片标签信息
            annotation_file_datas["tags"] = ",".join(tag_list) if tag_list else ""
            del annotation_file_datas["thumbnail_path"]
            datas.append(annotation_file_datas)
        annotation_files.data = datas
    return annotation_files


def get_annotation_tags(space_id, annotation_task_id):
    with sqlalchemy_session() as session:
        annotation_task_tags = (
            session.query(distinct(AnnotationLabelsModel.name))
            .filter(AnnotationLabelsModel.annotation_pictures_id == annotation_task_id)
            .all()
        )
    return annotation_task_tags


def get_annotation_pictures_tags(space_id, annotation_task_id, annotation_file_id, name, search_mode):
    with sqlalchemy_session() as session:
        picture_tags = []
        task_tags = []
        # 1，获取任务标签列表
        annotation_task = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.space_id == space_id, AnnotationTaskModel.id == annotation_task_id)
            .first()
        )
        if not annotation_task:
            raise NotFoundException(gettext("annotation task not found"))
        labels = [] if annotation_task.label_used is None else annotation_task.label_used.get("labels", [])

        # 2，获取图片标签详情
        annotation_pictures_tags = (
            session.query(AnnotationLabelsModel)
            .filter(
                AnnotationLabelsModel.annotation_file_id == annotation_file_id,
                AnnotationLabelsModel.annotation_task_id == annotation_task_id,
            )
            .order_by(AnnotationLabelsModel.updated_at.desc())
            .all()
        )
        # 3，去重合并，图片标签优先
        for pictures_tags_obj in annotation_pictures_tags:
            pictures_tags = AnnotationLabelsSchema().dump(pictures_tags_obj).data
            tag = pictures_tags["name"]
            pictures_tags["shapes_count"] = len(
                []
                if pictures_tags.get("annotation_info") is None
                else pictures_tags.get("annotation_info").get("shapes", [])
            )
            if pictures_tags["name"] in labels:
                labels.remove(tag)

            # 筛选
            if name:
                if search_mode == "like":
                    if re.search(name, tag):
                        picture_tags.append(pictures_tags)
                else:
                    if tag == name:
                        picture_tags.append(pictures_tags)
            else:
                picture_tags.append(pictures_tags)

        for tag in labels:
            if name:
                if search_mode == "like":
                    if re.search(name, tag):
                        task_tags.append({"name": tag})
                else:
                    if tag == name:
                        task_tags.append({"name": tag})
            else:
                task_tags.append({"name": tag})
    return picture_tags, task_tags


def get_annotation_file_tags(annotation_task_id, annotation_file_id):
    """
    获取图片标注信息
    """
    with sqlalchemy_session() as session:
        file_label = []
        # 1 获取图片标注信息
        annotation_file_label = (
            session.query(AnnotationLabelsModel)
            .filter(
                AnnotationLabelsModel.annotation_file_id == annotation_file_id,
                AnnotationLabelsModel.annotation_task_id == annotation_task_id,
            )
            .all()
        )
        # 2，去重合并，图片标签优先
        if not annotation_file_label:
            return file_label
        for file_tags_obj in annotation_file_label:
            file_tags = AnnotationLabelsSchema().dump(file_tags_obj).data
            file_tags["shapes_count"] = len(
                [] if file_tags.get("annotation_info") is None else file_tags.get("annotation_info").get("shapes", [])
            )
            file_label.append(file_tags)
    return file_label


def get_annotation_tag_list(annotation_task_id, annotation_file_id):
    with sqlalchemy_session() as session:
        annotation_picture_tags_list = (
            session.query(distinct(AnnotationLabelsModel.name))
            .filter(
                AnnotationLabelsModel.annotation_task_id == annotation_task_id,
                AnnotationLabelsModel.annotation_file_id == annotation_file_id,
                AnnotationLabelsModel.deleted.is_(False),
            )
            .all()
        )
        picture_tags = list(zip(*annotation_picture_tags_list))
    return {"tags": picture_tags[0] if picture_tags else picture_tags}


def get_annotation_tags_list_task(annotation_task_ids: list):
    with sqlalchemy_session() as session:
        annotation_task_tags_list = (
            session.query(distinct(AnnotationLabelsModel.name))
            .filter(
                AnnotationLabelsModel.annotation_task_id.in_(annotation_task_ids),
                AnnotationLabelsModel.deleted.is_(False),
            )
            .all()
        )
        task_tags = list(zip(*annotation_task_tags_list))
    return {"tags": task_tags[0] if task_tags else task_tags}


def get_annotation_picture_tags(annotation_task_id, annotation_file_id):
    with sqlalchemy_session() as session:
        annotation_picture_tags = (
            session.query(AnnotationLabelsModel)
            .filter(
                AnnotationLabelsModel.annotation_task_id == annotation_task_id,
                AnnotationLabelsModel.annotation_file_id == annotation_file_id,
            )
            .all()
        )
    return annotation_picture_tags


def get_annotation_file_detail(space_id, annotation_task_id, annotation_file_id, file_name, labels, user):
    with sqlalchemy_session() as session:
        annotation_task = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.space_id == space_id, AnnotationTaskModel.id == annotation_task_id)
            .first()
        )

        annotation_task_ids = [annotation_task.id]
        # 权限扩充 父任务可以看子任务所有图片详情
        if annotation_task.task_type == TaskTypeEnum.COLLABORATION:
            # 管理员
            if check_manage_permission():
                annotation_task_sub = (
                    session.query(AnnotationTaskModel)
                    .filter(
                        AnnotationTaskModel.space_id == space_id,
                        AnnotationTaskModel.parent_annotation_task_id == annotation_task.id,
                    )
                    .all()
                )

                annotation_task_ids += list({task.id for task in annotation_task_sub})
            else:
                # 协作任务查看用户数否有操作权限
                workers = [worker["username"] for worker in annotation_task.workers]
                if user.name not in workers:
                    raise BadRequestException(gettext("no permission to operate this task"))

                annotation_task_sub = (
                    session.query(AnnotationTaskModel)
                    .filter(
                        AnnotationTaskModel.space_id == space_id,
                        AnnotationTaskModel.parent_annotation_task_id == annotation_task.id,
                        AnnotationTaskModel.user_name == user.name,
                    )
                    .all()
                )

                annotation_task_ids += list({task.id for task in annotation_task_sub})

        # 先获取图片信息
        annotation_picture_tags = (
            session.query(AnnotationFilesModel)
            .filter(
                AnnotationFilesModel.annotation_task_id.in_(annotation_task_ids),
                AnnotationFilesModel.id == annotation_file_id,
            )
            .first()
        )

        if not annotation_picture_tags:
            raise NotFoundException(gettext("the file was not found"))
        # 之后更新图片信息里的annotation 信息
        picture_tags = get_annotation_picture_tags(AnnotationFilesModel.annotation_task_id, annotation_file_id)
        annotation_info = {}
        for tag_obj in picture_tags:
            tag_dic = AnnotationLabelsSchema().dump(tag_obj).data
            if labels is None:
                annotation_info[tag_dic["name"]] = tag_dic
            else:
                if tag_dic["name"] in labels.split(","):
                    annotation_info[tag_dic["name"]] = tag_dic

        annotation_picture_data = AnnotationFilesSchema().dump(annotation_picture_tags).data

        # 更改图片子任务id为父任务id
        # annotation_picture_data["annotation_task_id"] = annotation_task_id
        annotation_picture_data["label_info"] = annotation_info
        annotation_picture_data["file_paths"] = gen_workspace_file_detail(
            annotation_task.data_workspace_id, annotation_picture_tags.name, disable=True
        )
        return annotation_picture_data, 200


def listdir_nohidden(annotation_task: AnnotationTaskModel, workspace: DataWorkSpaceModel):
    data_type = annotation_task.data_type
    if not file_storage.exists(workspace.dst_path) or not file_storage.isdir(workspace.dst_path):
        raise BadRequestException(gettext("path {} dosen't exist or not directory").format(workspace.dst_path))
    # 依据数据类型过滤文件夹中的文件
    file_types = DataTypeEnum.value_label.get(data_type, [])

    eligibility_files_list = list_data_workspace_file(workspace, file_types)
    eligibility_files_list = [i["file_paths"] for i in eligibility_files_list]
    return eligibility_files_list


def get_annotation_file_list(space_id, annotation_task_id, user_id):
    with sqlalchemy_session() as session:
        annotation_file_base = (
            session.query(AnnotationFilesModel)
            .join(AnnotationTaskModel, AnnotationTaskModel.id == AnnotationFilesModel.annotation_task_id)
            .filter(AnnotationTaskModel.space_id == space_id,)
        )
        if check_manage_permission():
            annotation_file = annotation_file_base.filter(
                or_(
                    AnnotationTaskModel.id == annotation_task_id,
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                ),
            )
        else:
            annotation_file = annotation_file_base.filter(
                or_(
                    AnnotationTaskModel.id == annotation_task_id,
                    and_(
                        AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                        AnnotationTaskModel.user_id == user_id,
                        or_(
                            AnnotationTaskModel.parent_annotation_task_id.isnot(None),
                            AnnotationTaskModel.parent_annotation_task_id != "",
                        ),
                    ),
                ),
            )

        annotation_file_list = annotation_file.order_by(AnnotationFilesModel.name).all()
        return annotation_file_list


def get_picture_url(space_id, annotation_task_id, picture_index):
    with sqlalchemy_session() as session:
        annotation_task = (
            session.query(AnnotationFilesModel)
            .join(AnnotationTaskModel, AnnotationTaskModel.id == AnnotationFilesModel.annotation_task_id)
            .filter(
                AnnotationFilesModel.annotation_task_id == annotation_task_id,
                AnnotationFilesModel.index == picture_index,
                AnnotationTaskModel.space_id == space_id,
            )
            .first()
        )
        # 如果是tif格式，生成临时的jpg文件用于前台展示
        if annotation_task.path.endswith(".tif"):
            annotation_task_schema = AnnotationFilesSchema().dump(annotation_task).data
            tmp_dir = os.path.join(config.TEMP_IMG_DIR, annotation_task_id)
            if not os.path.exists(tmp_dir):
                os.makedirs(tmp_dir)
            temp_jpg = os.path.join(
                config.TEMP_IMG_DIR,
                annotation_task_id,
                annotation_task_schema["name"][0 : len(annotation_task_schema["name"]) - 3] + "jpg",
            )
            if not os.path.exists(temp_jpg):
                convert_tif2jpg(annotation_task.path, temp_jpg)
            annotation_task_schema["path"] = temp_jpg
            return annotation_task_schema
        return annotation_task


def remove_collect_list(space_id, annotation_task_id, index):
    with sqlalchemy_session() as session:
        annotation = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.id == annotation_task_id, AnnotationTaskModel.space_id == space_id)
            .first()
        )
        collected_files_list = annotation.collected_files_list[0:]
        collected_files_list.remove(str(index))
        annotation.collected_files_list = collected_files_list
        session.add(annotation)
        session.flush()


def get_densenet_dataset_index(text):
    with open(config.DENSENET_INDEX_PATH, "r", encoding="utf-8") as f:
        char_set = f.readlines()
    char_set = "".join([ch.strip("\n") for ch in char_set][1:] + ["卍"])
    return char_set.find(text) + 1


def save_densenet_dataset_file(annotation_info, annotation_picture):
    try:
        img_dir = annotation_picture.annotation_task.destination_path + "/images"
        if not os.path.exists(img_dir):
            os.makedirs(img_dir)

        # 将图片拷贝到img目录下
        file_name = annotation_picture.name
        image_path = annotation_picture.path
        data_file = annotation_picture.annotation_task.destination_path + "/data_train.json"
        if not os.path.exists(data_file):
            open(data_file, "w+").close()
        with open(data_file, "r", encoding="utf-8") as r:
            if not os.path.getsize(data_file):
                json_data = {}
            else:
                json_data = json.load(r)
        with open(data_file, "w", encoding="utf-8") as f:
            shapes = annotation_info["shapes"]
            for shape, i in zip(shapes, range(len(shapes))):
                coordinate = (
                    shape["points"][0][0],
                    shape["points"][0][1],
                    shape["points"][2][0],
                    shape["points"][2][1],
                )
                output_image_path = img_dir + "/" + annotation_picture.id + str(i) + file_name
                if os.path.exists(output_image_path):
                    os.remove(output_image_path)
                # 裁剪图片
                cut_out_picture(image_path, output_image_path, coordinate)
                image_key = annotation_picture.id + str(i) + file_name
                if shape["label"] != "无标签":
                    image_value = []
                    for text in shape["label"]:
                        index = get_densenet_dataset_index(text)
                        image_value.append(str(index))
                    json_data[image_key] = image_value
            json.dump(json_data, f)

        return True
    except Exception as e:
        raise BadRequestException(e)


def string_similar(s1, s2):
    return difflib.SequenceMatcher(None, s1, s2).quick_ratio()


def save_accuracy(annotation_picture, annotation_info):
    shapes = annotation_info["shapes"]
    text_info = ""
    for shape, i in zip(shapes, range(len(shapes))):
        text_info += annotation_info["shapes"][i]["label"]
    annotation_picture.accuracy = string_similar(text_info, annotation_picture.identification_text)
    return annotation_picture


def save_annotation_info(space_id, annotation_task_id, annotation_info):
    with sqlalchemy_session() as session:
        index = annotation_info["index"]
        annotation_picture = (
            session.query(AnnotationFilesModel)
            .filter(AnnotationFilesModel.annotation_task_id == annotation_task_id, AnnotationFilesModel.index == index)
            .first()
        )
        # 计算识别准确率
        if annotation_picture.identified == "True":
            save_accuracy(annotation_picture, annotation_info)
        result = save_densenet_dataset_file(annotation_info, annotation_picture)
        if result:
            # 如果是收藏的图片,需要移除收藏列表
            if annotation_picture.collected == "True":
                remove_collect_list(space_id, annotation_task_id, annotation_picture.index)
                annotation_picture.collected = "False"
            annotation_picture.destination_path = annotation_picture.annotation_task.destination_path
            annotation_picture.annotation_info = {
                "line_color": annotation_info["line_color"],
                "shapes": annotation_info["shapes"],
                "image_height": annotation_info["image_height"],
                "image_width": annotation_info["image_width"],
            }
            session.add(annotation_picture)
            session.flush()
            return {}, 200


def get_picture_tags_id(annotation_task_id, annotation_file_id):
    with sqlalchemy_session() as session:
        # 更新图片信息
        annotation_tags_id = (
            session.query(distinct(AnnotationLabelsModel.id))
            .filter(
                AnnotationLabelsModel.annotation_file_id == annotation_file_id,
                AnnotationLabelsModel.annotation_task_id == annotation_task_id,
            )
            .all()
        )

        tags_id = list(zip(*annotation_tags_id))
    return {"tags_id": tags_id[0] if tags_id else tags_id}


def save_file_annotation(space_id, annotation_task_id, picture_annotation_info: AnnotationFilesInfoSchema):
    with sqlalchemy_session() as session:
        # 分两步 保存标签标注信息，保存图片属性以及已标注状态
        annotation_file_id = picture_annotation_info["annotation_file_id"]
        marked = picture_annotation_info.get("marked")

        # 更新图片信息
        annotation_picture = (
            session.query(AnnotationFilesModel)
            .filter(
                AnnotationFilesModel.annotation_task_id == annotation_task_id,
                AnnotationFilesModel.id == annotation_file_id,
            )
            .first()
        )

        if annotation_picture is None:
            raise BadRequestException(gettext("The resource information was not found"))

        annotation_picture.marked = marked
        annotation_picture.property = picture_annotation_info.get("property")
        session.add(annotation_picture)

        # 获取现有的图片标签
        original_label_id_list = get_picture_tags_id(annotation_task_id, annotation_file_id).get("tags_id")
        current_label_id_list = []
        # 更新、新增标签信息
        for tag in picture_annotation_info["label_info"]:
            # 存在tag_id且不为空 更新原来标签
            label_id = tag.get("label_id", None)
            if label_id is not None and label_id != "":
                annotation_label = (
                    session.query(AnnotationLabelsModel).filter(AnnotationLabelsModel.id == label_id).first()
                )
                annotation_label.name = tag["name"]
                annotation_label.annotation_info = tag["annotation_info"]
                current_label_id_list.append(label_id)
            # 否则为该图片新增标签
            else:
                annotation_label = AnnotationLabelsModel(
                    id=str(uuid4()),
                    name=tag["name"],
                    annotation_info=tag["annotation_info"],
                    annotation_file_id=annotation_file_id,
                    annotation_task_id=annotation_task_id,
                )

                # 判断是否已存在该标签
                annotation_label_temp = (
                    session.query(AnnotationLabelsModel)
                    .filter(
                        AnnotationLabelsModel.name == annotation_label.name,
                        AnnotationLabelsModel.annotation_task_id == annotation_label.annotation_task_id,
                        AnnotationLabelsModel.annotation_file_id == annotation_label.annotation_file_id,
                    )
                    .first()
                )
                if annotation_label_temp:
                    raise ConflictException(
                        gettext("annotation tags with name {} already exists").format(annotation_label.name)
                    )

            session.add(annotation_label)

        # 清除图片冗余的标签
        delete_label_id = list(set(original_label_id_list) - set(current_label_id_list))
        annotation_labels = session.query(AnnotationLabelsModel).filter(AnnotationLabelsModel.id.in_(delete_label_id))
        for label in annotation_labels:
            label.delete()
            session.add(label)

        session.flush()
        return {}, 200


def write_label_txt(dataset_file_path, tags_list):
    file_name = "labels.txt"
    if not file_storage.exists(dataset_file_path):
        file_storage.makedirs(dataset_file_path)
    file_path = file_storage.join(dataset_file_path, file_name)

    with open(file_path, "w+", encoding="utf-8") as f:
        for tag in tags_list:
            f.write(tag + "\n")


def write_yolov5_txt_label(dataset, annotation_data):
    # 生成dataset.yaml 文件
    yaml_name = "dataset.yaml"
    yaml_file = file_storage.join(dataset.dataset_file_path, yaml_name)
    # 获取标注任务下的所有标签
    tags_list = annotation_data.get("tags")
    data_type = "images" if dataset.data_type == "image" else dataset.data_type
    with open(yaml_file, "w+", encoding="utf-8") as f:
        f.writelines(
            [
                f"train: /workspace/dataset/{data_type}/{DatasetTypeEnum.TRAIN}\n",
                f"val: /workspace/dataset/{data_type}/{DatasetTypeEnum.VALID}\n",
                f"test: /workspace/dataset/{data_type}/{DatasetTypeEnum.TEST}\n",
                f"nc: {len(tags_list)}\n",
                "names: {}\n".format(json.dumps(tags_list)),
            ]
        )

    write_label_txt(dataset.dataset_file_path, tags_list)
    for dataset_type, files in annotation_data["dataset_data"].items():
        # 同步源文件
        create_images_file(dataset, dataset_type, files)
        # 创建标注文件
        create_yolov5_txt_file(dataset, dataset_type, files, tags_list)
    return


def write_voc2017_txt_label(dataset, annotation_data):
    """
    生成北理工要求模板
    """
    # 创建文件目录
    voc2017_dir = file_storage.join(dataset.dataset_file_path, config.VOC2017_ROOT_DIR)
    jpeg_images_dir = file_storage.join(voc2017_dir, "JPEGImages")
    annotations_dir = file_storage.join(voc2017_dir, "Annotations")
    image_sets_main_dir = file_storage.join(voc2017_dir, "ImageSets", "Main")
    file_storage.makedirs(jpeg_images_dir)
    file_storage.makedirs(annotations_dir)
    file_storage.makedirs(image_sets_main_dir)
    # 文件分类
    train_files = annotation_data["dataset_data"].get("train")
    valid_files = annotation_data["dataset_data"].get("valid")
    test_files = annotation_data["dataset_data"].get("test")
    for file in train_files + valid_files + test_files:
        # 异步copy文件到JPEGImages
        batch_async_cp_file_only(path_hijack(file.file_path), os.path.join(jpeg_images_dir, file.file_name))
        # 生成缩略图
        filename = ".".join(file.file_name.split(".")[:-1]) + ".jpg"
        convert_pic_thumbnail(dataset.id, path_hijack(file.file_path), filename)
    # 生成分类txt文件
    train_files_filename_set = list(map(lambda e: e.file_name, train_files))
    valid_files_filename_set = list(map(lambda e: e.file_name, valid_files))
    test_files_filename_set = list(map(lambda e: e.file_name, test_files))
    with open(file_storage.join(image_sets_main_dir, "train.txt"), "w+", encoding="utf-8") as f:
        f.write("\n".join(train_files_filename_set))
    with open(file_storage.join(image_sets_main_dir, "test.txt"), "w+", encoding="utf-8") as f:
        f.write("\n".join(test_files_filename_set))
    with open(file_storage.join(image_sets_main_dir, "val.txt"), "w+", encoding="utf-8") as f:
        f.write("\n".join(valid_files_filename_set))
    with open(file_storage.join(image_sets_main_dir, "trainval.txt"), "w+", encoding="utf-8") as f:
        f.write("\n".join(valid_files_filename_set + train_files_filename_set))
    # 生成xml
    with sqlalchemy_session() as session:
        task_file_labels = (
            session.query(AnnotationLabelsModel).filter(
                AnnotationLabelsModel.annotation_task_id == annotation_data.get("task_data").id).all()
        )
    if len(task_file_labels) == 0:
        return
    for file in train_files + valid_files + test_files:
        file_labels = list(filter(lambda e: e.annotation_file_id == file.annotation_file_id, task_file_labels))
        if len(file_labels) == 0:  # 文件无label跳过
            continue
        objects = []
        for label in file_labels:
            for points in label.annotation_info.get("shapes"):
                point = points.get("points")
                objects.append({"xmin": point[0][0], "ymin": point[0][1], "xmax": point[2][0], "ymax": point[2][1]})
        create_file_path = file_storage.join(annotations_dir, file.file_name.split(".")[0] + ".xml")
        filename, filepath = file.file_name, file_storage.join(jpeg_images_dir, file.file_name)
        width, height = file.property.get("image_width"), file.property.get("image_height")
        _create_voc2017_xml(create_file_path, label.name, filename, filepath, width, height, objects)


def _create_voc2017_xml(create_file_path, label, filename, filepath, width, height, objects: list):
    """
    生成xml
    """
    if len(objects) == 0:
        return

    def create_child_node(node, child_node_name, child_node_text_value):
        child_node = doc.createElement(child_node_name)
        child_node_text = doc.createTextNode(str(child_node_text_value))
        child_node.appendChild(child_node_text)
        node.appendChild(child_node)

    doc = Document()
    annotation = doc.createElement("annotation")
    doc.appendChild(annotation)
    create_child_node(annotation, "folder", "JPEGImages")
    create_child_node(annotation, "filename", filename)
    create_child_node(annotation, "path", filepath)
    source = doc.createElement("source")
    create_child_node(source, "database", "Unknown")
    annotation.appendChild(source)
    size = doc.createElement("size")
    create_child_node(size, "width", width)
    create_child_node(size, "height", height)
    create_child_node(size, "depth", 1)
    annotation.appendChild(size)
    create_child_node(annotation, "segmented", 0)
    for fault in objects:
        bndbox = doc.createElement("bndbox")
        create_child_node(bndbox, "xmin", fault.get("xmin"))
        create_child_node(bndbox, "ymin", fault.get("ymin"))
        create_child_node(bndbox, "xmax", fault.get("xmax"))
        create_child_node(bndbox, "ymax", fault.get("ymax"))
        fault = doc.createElement("object")
        create_child_node(fault, "name", label)
        create_child_node(fault, "pose", "Unspecified")
        create_child_node(fault, "truncated", 0)
        create_child_node(fault, "difficult", 0)
        fault.appendChild(bndbox)
        annotation.appendChild(fault)
    with open(create_file_path, "w+", encoding="utf-8") as f:
        f.write(doc.toprettyxml(indent="  "))


def create_yolov5_txt_file(dataset, dataset_type, files, tags_list):
    try:
        dataset_type_file_path = file_storage.join(dataset.dataset_file_path, DataTypeEnum.LABELS, dataset_type)
        if not file_storage.exists(dataset_type_file_path):
            file_storage.makedirs(dataset_type_file_path)
        for file in files:
            # 图片属性
            width, heigth = file.property.get("image_width"), file.property.get("image_height")

            # 生成图片及标注文件
            file_name = file.file_name
            labels_file = file_storage.join(
                dataset_type_file_path, "{}.txt".format(".".join(file_name.split(".")[:-1]))
            )

            # 获取图片标签标注信息
            file_label = get_annotation_file_tags(file.annotation_task_id, file.annotation_file_id)

            file_label_dic = {tag["name"]: tag for tag in file_label}

            with open(labels_file, "w+", encoding="utf-8") as f:
                # 一次写入一行格式化后的坐标信息 格式：标签索引 left  upper  right  lower
                if width and heigth:
                    for key, value in file_label_dic.items():
                        index = tags_list.index(key)
                        if not value.get("annotation_info"):
                            continue
                        shapes = value["annotation_info"].get("shapes")
                        for shape in shapes:
                            if shape.get("points"):
                                normalize_data = image_annotation_normalize(
                                    shape["points"], float(width), float(heigth)
                                )
                                line = str("{} " * (len(normalize_data) + 1) + "\n").format(index, *normalize_data)
                                f.write(line)
                            else:
                                continue
                else:
                    f.write("")

        return True
    except Exception as e:
        raise BadRequestException(e)


def create_coco_json_file(dataset, dataset_type, files, categories):
    """
    创建coco json 标注文件，一个类型的数据集，一份标注文件
    """
    try:
        dataset_type_file_path = file_storage.join(dataset.dataset_file_path, DataTypeEnum.LABELS, dataset_type)
        if not file_storage.exists(dataset_type_file_path):
            file_storage.makedirs(dataset_type_file_path)

        coco_josn_file = file_storage.join(dataset_type_file_path, "_annotations.coco.json")
        # 功用
        json_datas = {}
        categories_hash = {categorie["name"]: categorie["id"] for categorie in categories}
        # 数据集信息
        info = {
            "year": datetime.datetime.now().strftime("%Y-%m-%d"),
            "version": "1",
            "description": "Exported from AQP",
            "date_created": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        # 认证信息
        license = [{"id": 1, "url": "https://creativecommons.org/licenses/by/4.0/", "name": "CC BY 4.0"}]
        # 数据集图片
        image = []
        # 数据集标注信息
        annotation = []
        # 图片id
        image_id = 0
        # 标注id
        annotation_id = 0
        for file in files:
            # 图片属性
            width, heigth = file.property.get("image_width"), file.property.get("image_height")
            file_name = file.file_name
            image_dic = {
                "id": image_id,  # 图片ID
                "width": width,  # 图片宽
                "height": heigth,  # 图片高
                "file_name": file_name,  # 图片名称
                "date_captured": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            image.append(image_dic)

            # 获取图片标签标注信息
            file_label = get_annotation_file_tags(file.annotation_task_id, file.annotation_file_id)

            file_label_dic = {tag["name"]: tag for tag in file_label}

            # 一次写入一行格式化后的坐标信息 格式：标签索引 left  upper  right  lower
            if width and heigth:
                # 标签信息
                for key, value in file_label_dic.items():
                    if not value.get("annotation_info"):
                        continue
                    shapes = value["annotation_info"].get("shapes", [])
                    # 标注框
                    for shape in shapes:
                        points = shape.get("points")
                        if points:
                            annotation.append(
                                {
                                    "id": annotation_id,
                                    "image_id": image_id,
                                    "category_id": categories_hash[key],
                                    "bbox": shape.get("points"),
                                    "area": calculate_graphics_area(points),
                                    "segmentation": [],
                                    "iscrowd": 0,
                                }
                            )

                            annotation_id += 1
                        else:
                            continue
            image_id += 1
        json_datas["info"] = info
        json_datas["license"] = license
        json_datas["categories"] = categories
        json_datas["image"] = image
        json_datas["annotation"] = annotation

        with open(coco_josn_file, "w", encoding="utf-8") as f:
            json.dump(json_datas, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        raise BadRequestException(e)


def write_coco_json_label(dataset, annotation_data):
    tags_list = annotation_data.get("tags")
    categories = []
    tag_num = 0
    write_label_txt(dataset.dataset_file_path, tags_list)
    for tag in tags_list:
        categories.append({"id": tag_num, "name": tag, "supercategory": "none"})
        tag_num += 1
    for dataset_type, files in annotation_data["dataset_data"].items():
        # 同步源文件
        create_images_file(dataset, dataset_type, files)
        # 创建标注文件
        create_coco_json_file(dataset, dataset_type, files, categories)


def write_vol_xml_file(file, labels_file, file_label_dic):

    # 创建dom树
    annotation = ET.Element("annotation")  # 最外面的标签名 根标签
    filename = ET.SubElement(annotation, "filename")  # 对应的参数是：,父级标签是谁，当前标签名，当前标签属性与值
    owner = ET.SubElement(annotation, "owner")
    size = ET.SubElement(annotation, "size")
    segmented = ET.SubElement(annotation, "segmented")
    folder = ET.SubElement(annotation, "folder")
    filename.text = file.file_name
    folder.text = "RSDS2016"
    segmented.text = "0"

    # owner
    owner_name = ET.SubElement(owner, "name")
    flickrid = ET.SubElement(owner, "flickrid")
    owner_name.text = "AQP"
    flickrid.text = "I do not know"

    # size
    width = ET.SubElement(size, "width")
    height = ET.SubElement(size, "height")
    depth = ET.SubElement(size, "depth")
    depth.text = "3"
    width.text = file.property.get("image_width", "Null")
    height.text = file.property.get("image_height", "Null")

    for key, value in file_label_dic.items():
        if not value.get("annotation_info"):
            annotation_object = ET.SubElement(annotation, "object")
            object_name = ET.SubElement(annotation_object, "name")
            object_name.text = key
            continue
        shapes = value["annotation_info"].get("shapes")
        # 图片检测
        if shapes:
            for shape in shapes:
                # TODO 多边形，暂只考虑矩形
                points = shape.get("points")
                if points:
                    annotation_object = ET.SubElement(annotation, "object")
                    object_name = ET.SubElement(annotation_object, "name")
                    pose = ET.SubElement(annotation_object, "pose")
                    difficult = ET.SubElement(annotation_object, "difficult")
                    truncated = ET.SubElement(annotation_object, "truncated")
                    pose.text = "Left"
                    difficult.text = "0"
                    truncated.text = "1"
                    object_name.text = key

                    # bndbox
                    bndbox = ET.SubElement(annotation_object, "bndbox")
                    xmin = ET.SubElement(bndbox, "xmin")
                    ymin = ET.SubElement(bndbox, "ymin")
                    ymax = ET.SubElement(bndbox, "ymax")
                    xmax = ET.SubElement(bndbox, "xmax")
                    xmin.text = str(points[0][0])
                    ymin.text = str(points[0][1])
                    ymax.text = str(points[2][1])
                    xmax.text = str(points[2][0])

        # 图片分类
        else:
            annotation_object = ET.SubElement(annotation, "object")
            object_name = ET.SubElement(annotation_object, "name")
            object_name.text = key

    # 写文件
    xml_string = ET.tostring(annotation)
    xml_write = minidom.parseString(xml_string)
    with open(labels_file, "w") as handle:
        xml_write.writexml(handle, indent="", addindent="\t", newl="\n", encoding="utf-8")

    return


def create_vol_xml_file(dataset, dataset_type, files):
    try:
        dataset_type_file_path = file_storage.join(dataset.dataset_file_path, DataTypeEnum.LABELS, dataset_type)
        if not file_storage.exists(dataset_type_file_path):
            file_storage.makedirs(dataset_type_file_path)
        for file in files:
            # 生成图片及标注文件
            file_name = file.file_name
            labels_file = file_storage.join(
                dataset_type_file_path, "{}.xml".format(".".join(file_name.split(".")[:-1]))
            )

            # 获取图片标签标注信息
            file_label = get_annotation_file_tags(file.annotation_task_id, file.annotation_file_id)
            file_label_dic = {tag["name"]: tag for tag in file_label}

            write_vol_xml_file(file, labels_file, file_label_dic)
        return
    except Exception as e:
        raise BadRequestException(e)


def write_vol_xml_label(dataset, annotation_data):
    tags_list = annotation_data.get("tags")
    write_label_txt(dataset.dataset_file_path, tags_list)
    for dataset_type, files in annotation_data["dataset_data"].items():
        # 同步源文件
        create_images_file(dataset, dataset_type, files)
        # 创建标注文件
        create_vol_xml_file(dataset, dataset_type, files)


def create_images_file(dataset: DataSetModel, dataset_type: str, files: list):
    """
    同步源文件
    """
    data_type = "images" if dataset.data_type == "image" else dataset.data_type
    for file in files:
        # /dataset/dataset_id/images/train
        dataset_type_file_path = file_storage.join(dataset.dataset_file_path, "images", dataset_type)
        if not file_storage.exists(dataset_type_file_path):
            file_storage.makedirs(dataset_type_file_path)
        # 复制文件
        batch_async_cp_file_only(path_hijack(file.file_path), path_hijack(dataset_type_file_path))
        # 批量生成缩略图
        filename = ".".join(file.file_name.split(".")[:-1]) + ".jpg"
        convert_pic_thumbnail(dataset.id, path_hijack(file.file_path), filename)


def get_image_label(annotation_file_id, annotation_task_id):
    # 获取图片标签
    with sqlalchemy_session() as session:
        annotation_label = (
            session.query(AnnotationLabelsModel)
            .filter(
                AnnotationLabelsModel.annotation_task_id == annotation_task_id,
                AnnotationLabelsModel.annotation_file_id == annotation_file_id,
            )
            .first()
        )

        return annotation_label


def create_image_folder_file(dataset: DataSetModel, dataset_type: str, files: list):
    """
    同步源文件
    """
    for file in files:
        # /dataset/dataset_id/images/train
        # data_type = "images" if dataset.data_type == "image" else dataset.data_type
        dataset_type_file_path = dataset.dataset_file_path
        if not file_storage.exists(dataset_type_file_path):
            file_storage.makedirs(dataset_type_file_path)

        # TODO 多标签区分需要在这里优化，当前只做单标签
        annotation_label = get_image_label(file.annotation_file_id, file.annotation_task_id)
        if not annotation_label:
            continue
        # 获取图片的标签，将图片放到标签文件夹
        image_label_file_path = file_storage.join(dataset_type_file_path, annotation_label.name)
        # 创建标签文件夹
        if not file_storage.exists(image_label_file_path):
            file_storage.makedirs(image_label_file_path)
        # 复制文件
        batch_async_cp_file_only(path_hijack(file.file_path), path_hijack(image_label_file_path))
        # 批量生成缩略图
        filename = ".".join(file.file_name.split(".")[:-1]) + ".jpg"
        convert_pic_thumbnail(dataset.id, path_hijack(file.file_path), filename)


def create_image_folder_label_file(dataset, dataset_type, tags_list):
    # 标签写入txt文件，一标签一行
    file_name = "labels.txt"
    dataset_type_file_path = dataset.dataset_file_path
    if not file_storage.exists(dataset_type_file_path):
        file_storage.makedirs(dataset_type_file_path)
    file_path = file_storage.join(dataset_type_file_path, file_name)

    with open(file_storage.path_hijack(file_path), "w+", encoding="utf-8") as f:
        for tag in list(OrderedSet(tags_list)):
            f.write(tag + "\n")


def write_image_folder_label(dataset, annotation_data):
    """
    图像文件格式: /数据集/数据集类型/标签/图片
    eg：/dataset/image/train/dag/1.png,/dataset/image/train/cat/1.png
    """
    # 获取标注任务下的所有标签
    tags_list = annotation_data.get("tags")
    write_label_txt(dataset.dataset_file_path, tags_list)
    for dataset_type, files in annotation_data["dataset_data"].items():
        # 创建图像文件格式的文件
        create_image_folder_file(dataset, dataset_type, files)
        create_image_folder_label_file(dataset, dataset_type, tags_list)


#


def assign_dataset_file(dataset, annotation_data):
    """
    分流数据集文件
    """
    # 创建数据集文件夹
    try:
        if not file_storage.exists(dataset.dataset_file_path):
            file_storage.makedirs(dataset.dataset_file_path)

        # 依据标注类型生成标注文件
        if dataset.data_type == DataTypeEnum.IMG_FILE:
            if dataset.label_format == LabelFormatTypeEnum.YOLOV5_TXT:
                write_yolov5_txt_label(dataset, annotation_data)
            elif dataset.label_format == LabelFormatTypeEnum.VOC2017_TXT:
                # 北理工算法目录格式
                write_voc2017_txt_label(dataset, annotation_data)
            elif dataset.label_format == LabelFormatTypeEnum.COCO_JSON:
                write_coco_json_label(dataset, annotation_data)
            elif dataset.label_format == LabelFormatTypeEnum.VOC_XML:
                write_vol_xml_label(dataset, annotation_data)
            elif dataset.label_format == LabelFormatTypeEnum.IMAGE_FOLDER:
                write_image_folder_label(dataset, annotation_data)
            else:
                raise BadRequestException(gettext("label format error"))
        elif dataset.data_type == DataTypeEnum.TEXT_FILE:
            LOG.info("miss data type text")
            pass
        elif dataset.data_type == DataTypeEnum.VIDEO_FILE:
            LOG.info("miss data type video")
            pass
        elif dataset.data_type == DataTypeEnum.AUDIO_FILE:
            LOG.info("miss data type audio")
            pass
        else:
            raise BadRequestException(gettext("data type error"))

    except Exception as e:
        file_storage.delete(dataset.dataset_file_path)
        raise e


def generate_dataset_file(dataset: DataSetModel, annotation_task: AnnotationTaskModel, split_ratio):
    """
    生成数据集文件
    """
    # 原始文件路径 --> 数据集路径；数据集路径 /dataset/dataset_id/image/train&vail&test; 此过程预留训练、验证、测试集采样比例
    with sqlalchemy_session() as session:
        # 获取任务对应的源文件信息
        annotation_tasks_files = (
            session.query(
                AnnotationTaskModel.id.label("annotation_task_id"),
                AnnotationTaskModel.name.label("task_name"),
                AnnotationTaskModel.annotation_type,
                AnnotationTaskModel.data_type,
                AnnotationFilesModel.id.label("annotation_file_id"),
                AnnotationFilesModel.name.label("file_name"),
                AnnotationFilesModel.path.label("file_path"),
                AnnotationFilesModel.property.label("property"),
            )
            .filter(
                or_(
                    AnnotationTaskModel.id == annotation_task.id,
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task.id,
                ),
                AnnotationTaskModel.space_id == annotation_task.space_id,
            )
            .join(AnnotationFilesModel, AnnotationTaskModel.id == AnnotationFilesModel.annotation_task_id)
        )

        # 对数据进行分割，分配的不同类型的数据集文件夹中
        total = annotation_tasks_files.count()
        # 分配顺序 验证集-测试集-训练集
        valid_count = round(split_ratio.get("valid") * total)
        test_count = round(split_ratio.get("test") * total)
        train_count = total - valid_count - test_count

        # 简单分配数据集
        # 源文件和标签
        annotation_tasks_files_list = annotation_tasks_files.all()
        # annotation 汇总信息
        annotation_data = {}
        annotation_task_ids = list(
            {annotation_task_file.annotation_task_id for annotation_task_file in annotation_tasks_files_list}
        )
        annotation_data["tags"] = get_annotation_tags_list_task(annotation_task_ids).get("tags")
        dataset_dic = {}
        if valid_count > 0:
            dataset_dic["valid"] = annotation_tasks_files_list[:valid_count]
        if train_count > 0:
            dataset_dic["train"] = annotation_tasks_files_list[valid_count : valid_count + train_count]
        if test_count > 0:
            dataset_dic["test"] = annotation_tasks_files_list[valid_count + train_count :]

        annotation_data["dataset_data"] = dataset_dic
        annotation_data["task_data"] = annotation_task
        # 分配文件
        assign_dataset_file(dataset, annotation_data)


def get_dataset_one(space_id, dataset_id):
    with sqlalchemy_session() as session:
        dataset = (
            session.query(DataSetModel).filter(DataSetModel.id == dataset_id, DataSetModel.space_id == space_id).first()
        )
        return dataset


def save_txt_file(annotation_info, annotation_picture):
    try:
        txt_dir = annotation_picture.annotation_task.destination_path + "/txt"
        img_dir = annotation_picture.annotation_task.destination_path + "/img"
        if not os.path.exists(img_dir):
            os.makedirs(img_dir)

        # 将图片拷贝到img目录下
        # file_storage.copy(annotation_picture.path, os.path.join(img_dir, annotation_picture.name))

        if not os.path.exists(txt_dir):
            os.makedirs(txt_dir)
        file_name = annotation_picture.name.split(".")[0]
        with open(txt_dir + "/gt_" + file_name + ".txt", "w", encoding="utf-8") as f:
            shapes = annotation_info["shapes"]
            for shap in shapes:
                line = ""
                for point in shap["points"]:
                    for value in point:
                        line = line + str(int(value)) + ","
                line += "1.000000\n"
                f.write(line)
        return True
    except Exception as e:
        raise BadRequestException(e)


def save_json_file(annotation_info, annotation_picture):
    try:
        json_data = {}
        shapes = annotation_info["shapes"]
        image_path = annotation_info["image_path"]
        image_height = annotation_info["image_height"]
        image_width = annotation_info["image_width"]
        line_color = annotation_info["line_color"]
        # 读取原文件
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")
        json_data["image_path"] = image_path
        json_data["image_height"] = image_height
        json_data["image_width"] = image_width
        json_data["line_color"] = line_color
        json_data["shapes"] = shapes
        json_data["imageData"] = image_data
        json_name = annotation_picture.name.split(".")[0]
        # 保存成json文件
        with open(
            annotation_picture.annotation_task.destination_path + "/" + json_name + ".json", "w", encoding="utf-8"
        ) as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        raise BadRequestException(e)


def collect_annotation_image(space_id, annotation_task_id, picture_index):
    # 图片index 加入收藏列表
    with sqlalchemy_session() as session:
        annotation = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.id == annotation_task_id, AnnotationTaskModel.space_id == space_id)
            .first()
        )
        annotation.collected_files_list = annotation.collected_files_list + [picture_index]
        session.add(annotation)
        session.flush()


def tif2jpg(tif_path, jpg_path):
    Image.open(tif_path).save(jpg_path)


def deleteTempImgDir(task_id):
    if os.path.exists(os.path.join(config.TEMP_IMG_DIR, task_id)):
        file_storage.delete(os.path.join(config.TEMP_IMG_DIR, task_id))


def delete_annotation_file(annotation_task_id):
    with sqlalchemy_session() as session:
        annotation_tasks = (
            session.query(AnnotationTaskModel).filter(AnnotationTaskModel.id == annotation_task_id).first()
        )
        # 清除标注任务的标注文件
        task_dir = annotation_tasks.destination_path + "/{}".format(annotation_task_id)
        if os.path.exists(task_dir):
            shutil.rmtree(task_dir)


def cut_out_picture(image_path, output_path, coordinate):
    img = Image.open(image_path).convert("RGB")
    cropped = img.crop(coordinate)  # (left, upper, right, lower)
    cropped.save(output_path, quality=95)


def ocr_algorithm(space_id, annotation_task_id, annotation_info):
    try:
        with sqlalchemy_session() as session:
            index = annotation_info["index"]
            annotation_picture = (
                session.query(AnnotationFilesModel)
                .filter(
                    AnnotationFilesModel.annotation_task_id == annotation_task_id, AnnotationFilesModel.index == index,
                )
                .first()
            )
            shapes = annotation_info["shapes"]
            image_path = annotation_picture.path
            base_output_path = annotation_picture.annotation_task.destination_path
            image_name = annotation_picture.name
            identification_text = ""
            for shape, i in zip(shapes, range(len(shapes))):
                coordinate = (
                    shape["points"][0][0],
                    shape["points"][0][1],
                    shape["points"][2][0],
                    shape["points"][2][1],
                )
                output_image_path = base_output_path + "/" + str(i) + image_name
                if os.path.exists(output_image_path):
                    os.remove(output_image_path)
                cut_out_picture(image_path, output_image_path, coordinate)
                url = config.OCR_URL + "/densenet"
                headers = {"Content-Type": "application/json"}
                data = {"image_path": output_image_path}
                results = requests.post(url, data=json.dumps(data), headers=headers)
                if results.status_code == 200:
                    if results.text != "{}":
                        list = json.loads(results.text)
                        identification_text += "".join(list)
                        annotation_info["shapes"][i]["label"] = "".join(list)
                    else:
                        annotation_info["shapes"][i]["label"] = ""
                else:
                    annotation_info["shapes"][i]["label"] = ""
                os.remove(output_image_path)
            annotation_picture.identification_text = identification_text
            annotation_picture.identified = "True"
            session.add(annotation_picture)
            return annotation_info
    except Exception as e:
        raise BadRequestException(e)


def check_manage_permission(route_name="DataWorkSpaceList", access_code="annotation.manage"):
    space = g.space
    user = g.user
    if user and user.platform_role == USER_PLATFORM_ADMIN:
        return True
    with sqlalchemy_session() as session:
        # 先查角色
        space_user = (
            session.query(SpaceUserRelationship)
            .filter(SpaceUserRelationship.space_id == space.id, SpaceUserRelationship.user_id == user.id)
            .first()
        )
        if not (space_user or space_user.space_role_id):
            raise ForbiddenException(gettext("space {} user {} has no role").format(space.id, user.id))

        # 查是否有工作区标注任务管理员权限
        manage_permissions = (
            session.query(Permission)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .filter(
                RolePermission.role_id == space_user.space_role_id,
                Permission.route_name == route_name,
                Permission.access_code == access_code,
            )
            .first()
        )
        if manage_permissions:
            return True
        else:
            return False


def list_annotation_datasets(space_id):
    with sqlalchemy_session() as session:

        dataset_name = (
            session.query(DataSetModel.name)
            .filter(DataSetModel.space_id == space_id, DataSetModel.deleted.is_(False))
            .group_by(DataSetModel.name)
            .order_by(func.max(DataSetModel.updated_at).desc())
        ).all()

        return list(map(lambda x: {"name": x[0]}, dataset_name))
