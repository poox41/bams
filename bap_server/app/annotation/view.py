import logging
from uuid import uuid4

from sqlalchemy import and_
from app.annotation.service import (
    list_annotation_task,
    delete_annotation_task,
    get_annotation_file,
    get_annotation_tags,
    save_annotation_info,
    update_annotation_task,
    collect_annotation_image,
    remove_collect_list,
    ocr_algorithm,
    delete_tags_annotation,
    get_annotation_picture_tags,
    get_annotation_tags_list_task,
    get_annotation_pictures_tags,
    delete_tags_name_annotation,
    get_workspace,
    list_multi_annotation,
    list_annotation_task_simple,
    get_annotation_task_detail,
    generate_dataset_file,
    delete_annotation_task_tags,
    get_annotation_file_list,
    get_annotation_file_detail,
    save_file_annotation,
    synchronize_dataspace_annotation,
    list_annotation_datasets,
    get_annotation_child_task,
)
from app.annotation.schema import (
    AnnotationFilesSchema,
    AnnotationInfoSchema,
    AnnotationLabelsSchema,
    AnnotationFilesInfoSchema,
    LabelGroupIdsSchema,
)
from app.annotation.service import get_picture_url
from app.annotation.models import AnnotationTaskModel, AnnotationFilesModel, TaskStatusEnum, TaskTypeEnum
from app.annotation.schema import AnnotationTaskSchema
from app.annotation.service import create_annotation_task, create_annotation_task_tags
from app.auth.auth import get_current_user
from flask import request
from flask_babel import lazy_gettext as gettext
from orderedset import OrderedSet

from app.config.common import config
from app.datasets.models import DataSetModel, ImportMethodEnum, LabelFormatTypeEnum
from app.datasets.schema import DataSetSchema
from app.datasets.service import check_dateset_exists_by_name_version, get_dataset_label_files
from app.label.models import TagGroupModel, TagLabelModel
from app.label.service import list_label_group
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException

LOG = logging.getLogger(__name__)

default_ratio = dict(train=1, valid=0, test=0)


def get_picture_url_view(space_id, annotation_task_id, picture_index):
    annotation_picture = get_picture_url(space_id, annotation_task_id, picture_index)
    if not annotation_picture:
        return {}
    return AnnotationFilesSchema().dump(annotation_picture).data, 200


def get_annotation_tags_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_id = current_user.id
    return get_annotation_tags(space_id, annotation_task_id)


def get_annotation_tags_list_task_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_id = current_user.id
    annotation_task_ids = [annotation_task_id]
    return get_annotation_tags_list_task(annotation_task_ids)


def get_annotation_pictures_tags_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_id = current_user.id
    annotation_file_id = request.args.get("annotation_file_id")
    name = request.args.get("name")
    search_mode = request.args.get("search_mode")
    # 在这里进行数据合并
    picture_tags, task_tags = get_annotation_pictures_tags(
        space_id, annotation_task_id, annotation_file_id, name, search_mode
    )
    # 过滤查询
    labels_list = picture_tags + task_tags

    return {"labels": labels_list}


def get_annotation_file_view(space_id, annotation_task_id):
    """
    获取文件列表
    """
    data_workspace_id = request.args.get("data_workspace_id")
    tags = request.args.get("tags")
    marked = request.args.get("marked")
    if marked in ("True", "true"):
        marked = True
    elif marked in ("False", "false"):
        marked = False
    else:
        marked = None
    worker = request.args.get("worker")
    file_name = request.args.get("file_name")
    search_mode = request.args.get("search_mode", "equal")
    current_user = get_current_user()
    user_id = current_user.id
    return get_annotation_file(
        space_id, annotation_task_id, data_workspace_id, tags, marked, worker, user_id, file_name, search_mode
    )


def get_annotation_picture_tags_view(space_id, annotation_file_id):
    current_user = get_current_user()
    user_id = current_user.id
    return get_annotation_picture_tags(space_id, annotation_file_id)


def get_annotation_file_list_view(space_id, annotation_task_id):
    """
    获取任务下资源列表
    """
    current_user = get_current_user()
    user_id = current_user.id
    return get_annotation_file_list(space_id, annotation_task_id, user_id)


def get_annotation_file_detail_view(space_id, annotation_task_id):
    annotation_file_id = request.args.get("annotation_file_id")
    file_name = request.args.get("file_name")
    labels = request.args.get("labels", None)
    if not annotation_file_id and not file_name:
        raise BadRequestException(gettext("annotation_file_id and file_name cannot be null at the same time"))
    user = get_current_user()
    return get_annotation_file_detail(space_id, annotation_task_id, annotation_file_id, file_name, labels, user)


def delete_annotation_task_tags_view(space_id, annotation_task_id):
    """
    更新任务内单个标签
    """
    current_user = get_current_user()
    user_name = current_user.name
    labels = request.args.get("labels")
    force = request.args.get("force")

    return delete_annotation_task_tags(space_id, annotation_task_id, user_name, labels, force)


def create_annotation_task_tags_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_name = current_user.name
    annotation_tags_schema, _ = AnnotationLabelsSchema(only=("name",)).load(request.get_json())
    if annotation_tags_schema.get("name") is None:
        raise BadRequestException(gettext("name is required"))

    return create_annotation_task_tags(space_id, annotation_task_id, user_name, annotation_tags_schema)


def list_annotation_task_view(space_id, data_workspace_id):
    current_user = get_current_user()
    user_id = current_user.id
    task_type = request.args.get("task_type")

    annotation_tasks = list_annotation_task(space_id, data_workspace_id, user_id, task_type)

    annotation_tasks_new = []
    for annotation_task in annotation_tasks:
        task = AnnotationTaskSchema(exclude=("space", "user")).dump(annotation_task).data
        annotated = int(task.get("annotated"))
        total = 1 if int(task.get("total")) == 0 else int(task.get("total"))
        task["annotated_per"] = "{}%".format(str(int(annotated / total * 100)))
        annotation_tasks_new.append(task)
    return annotation_tasks_new


def list_annotation_task_simple_view(space_id, data_workspace_id):
    """
    简单标注任务列表视图
    """
    current_user = get_current_user()
    user_id = current_user.id
    task_type = request.args.get("task_type")

    annotation_tasks = list_annotation_task_simple(space_id, data_workspace_id, user_id, task_type)

    return annotation_tasks


def list_multi_annotation_view(space_id):
    """
    多人标注任务列表视图
    """
    current_user = get_current_user()
    user_id = current_user.id
    name = request.args.get("name")
    search_mode = request.args.get("search_mode", "equal")

    multi_annotation_task = list_multi_annotation(space_id, user_id, name, search_mode)

    return multi_annotation_task


def get_annotation_task_detail_view(space_id, annotation_task_id):
    """
    获取
    """
    current_user = get_current_user()
    user_name = current_user.name
    annotation_task_detail = get_annotation_task_detail(space_id, annotation_task_id)

    annotation_task_ids = get_annotation_child_task(space_id, annotation_task_id)
    # 返回正在使用的标签
    tags_dict = get_annotation_tags_list_task(annotation_task_ids)
    labels = tags_dict.get("tags", [])
    annotation_task_detail_dic = AnnotationTaskSchema().dump(annotation_task_detail).data
    annotation_task_detail_dic["label_used"] = {"labels": labels}
    return annotation_task_detail_dic


def create_annotation_task_view(space_id):
    current_user = get_current_user()
    user_id = current_user.id
    user_name = current_user.name
    annotation_task_schema, _ = AnnotationTaskSchema(
        only=("name", "data_type", "annotation_type", "task_type", "manager", "workers", "data_workspace_id")
    ).load(request.get_json())
    if "name" not in annotation_task_schema:
        raise BadRequestException(gettext("name is required"))
    data_workspace_id = annotation_task_schema.get("data_workspace_id")
    if not data_workspace_id or data_workspace_id == "":
        raise BadRequestException(gettext("data_workspace_id is required"))
    # 查询workspace 的文件夹路径
    workspace = get_workspace(space_id, data_workspace_id)

    annotation_task = AnnotationTaskModel(
        id=str(uuid4()),
        source_path=workspace.dst_path,
        name=annotation_task_schema["name"],
        data_type=annotation_task_schema.get("data_type"),
        annotation_type=annotation_task_schema["annotation_type"],
        task_type=annotation_task_schema.get("task_type"),
        status=TaskStatusEnum.SUCCESS,
        manager=annotation_task_schema.get("manager") if annotation_task_schema.get("manager") else user_name,
        workers=annotation_task_schema["workers"],
        data_workspace_id=annotation_task_schema["data_workspace_id"],
        user_id=user_id,
        user_name=user_name,
        space_id=space_id,
    )

    return create_annotation_task(annotation_task, workspace)


def delete_annotation_task_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_name = current_user.name
    return delete_annotation_task(space_id, annotation_task_id, user_name)


def delete_annotation_tags_view(space_id, annotation_tag_id):
    current_user = get_current_user()
    user_id = current_user.id
    return delete_tags_annotation(space_id, annotation_tag_id)


def delete_annotation_tags_name_view(space_id, annotation_task_id):
    tags_name = request.args.get("tags_name", "")
    force = request.args.get("force", "False")
    current_user = get_current_user()
    user_id = current_user.id
    return delete_tags_name_annotation(space_id, annotation_task_id, tags_name, force)


def update_annotation_task_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_id = current_user.id
    annotation_task_schema, _ = AnnotationTaskSchema(only=("workers",)).load(request.get_json())
    with sqlalchemy_session() as session:
        annotation_task = (
            session.query(AnnotationTaskModel)
            .filter(
                AnnotationTaskModel.id == annotation_task_id,
                AnnotationTaskModel.space_id == space_id,
                AnnotationTaskModel.user_id == user_id,
            )
            .first()
        )
        # 单人/协作任务 更新基本任务的标签组
        for k, v in annotation_task_schema.items():
            setattr(annotation_task, k, v)

        # 协作任务 也要更新子任务的标签组
        if annotation_task.task_type == TaskTypeEnum.COLLABORATION:
            annotation_task_child = (
                session.query(AnnotationTaskModel)
                .filter(
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                    AnnotationTaskModel.space_id == space_id,
                )
                .all()
            )
            for task_child in annotation_task_child:
                for k, v in annotation_task_schema.items():
                    setattr(task_child, k, v)
                update_annotation_task(task_child)

        return update_annotation_task(annotation_task), 200


def list_label_group_view(space_id):
    """标签组列表"""
    return list_label_group(space_id, paginated=False)


def update_annotation_task_label_view(space_id, annotation_task_id):
    """
    导入标签组
    """
    current_user = get_current_user()
    user_id = current_user.id
    label_group_name_schema, _ = LabelGroupIdsSchema().load(request.get_json())
    label_group_name = label_group_name_schema.get("label_group_name")

    # 查询标签组&标签组下的标签
    with sqlalchemy_session() as session:
        # 更新标签
        annotation_task = (
            session.query(AnnotationTaskModel)
            .filter(AnnotationTaskModel.id == annotation_task_id, AnnotationTaskModel.space_id == space_id,)
            .first()
        )
        if not annotation_task:
            raise NotFoundException(gettext("annotation task not found"))

        tag_group = (
            session.query(TagGroupModel.label_group_name, TagLabelModel.label_name)
            .filter(TagGroupModel.space_id == space_id, TagGroupModel.label_group_name.in_(label_group_name))
            .join(
                TagLabelModel,
                and_(TagGroupModel.id == TagLabelModel.tag_group_id, TagGroupModel.space_id == TagLabelModel.space_id),
            )
            .filter(TagLabelModel.deleted.is_(False))
            .all()
        )

        # 只记录标签
        label_list = []
        for tag in tag_group:
            if tag[1] not in label_list:
                label_list.append(tag[1])

        # 单人/协作任务 更新基本任务的标签组
        old_labels = [] if annotation_task.label_used is None else annotation_task.label_used.get("labels", [])
        labels = list(OrderedSet(old_labels) | OrderedSet(label_list))
        annotation_task.label_used = {"labels": labels}
        # 协作任务 也要更新子任务的标签组
        if annotation_task.task_type == TaskTypeEnum.COLLABORATION:
            annotation_task_child = (
                session.query(AnnotationTaskModel)
                .filter(
                    AnnotationTaskModel.parent_annotation_task_id == annotation_task_id,
                    AnnotationTaskModel.space_id == space_id,
                )
                .all()
            )
            for task_child in annotation_task_child:
                task_child.label_used = {"labels": labels}
                session.add(task_child)
        session.add(annotation_task)
        session.flush()

        return annotation_task, 200


def save_annotation_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_id = current_user.id
    annotation_info, _ = AnnotationInfoSchema(exclude=("id")).load(request.get_json())
    return save_annotation_info(space_id, annotation_task_id, annotation_info)


# TODO
def save_file_annotation_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_id = current_user.id
    # 重新定义Schema
    picture_annotation_info, _ = AnnotationFilesInfoSchema().load(request.get_json())
    return save_file_annotation(space_id, annotation_task_id, picture_annotation_info)


def synchronize_dataspace_annotation_view(space_id, annotation_task_id):
    """
    同步工作台数据到任务
    """
    dataspace_info, _ = AnnotationTaskSchema(exclude=("id")).load(request.get_json())
    data_workspace_id = dataspace_info.get("data_workspace_id")
    if not data_workspace_id:
        raise BadRequestException(gettext("data_workspace_id can not be null"))
    return synchronize_dataspace_annotation(space_id, annotation_task_id, data_workspace_id)


def publish_annotation_dataset_view(space_id, annotation_task_id):
    # 分两类：发布已有数据集、发布新数据集
    # 创建数据集任务
    current_user = get_current_user()
    user_name = current_user.name
    user_id = current_user.id
    dataset_data, _ = DataSetSchema(
        only=(
            "dataset_id",
            "name",
            "version",
            "description",
            "data_type",
            "annotation_type",
            "label_format",
            "dataset_type",
            "publish_method",
            "ratio",
        )
    ).load(request.get_json())
    with sqlalchemy_session() as session:
        annotation_task = (
            session.query(AnnotationTaskModel).filter(AnnotationTaskModel.id == annotation_task_id).first()
        )
        if not annotation_task:
            raise NotFoundException(gettext("annotation task not found"))
        name = dataset_data.get("name")
        version = dataset_data.get("version")
        if not name:
            raise ConflictException(gettext("dataset with name {} can not be null").format(name))
        if check_dateset_exists_by_name_version(space_id, name, version):
            raise ConflictException(gettext("dataset with name {} version {} already exists ").format(name, version))

        label_format = dataset_data.get("label_format")
        # 数据集按比例分配, 当前不对图片分类的ImageFolder标注格式进行分配处理
        if label_format in [LabelFormatTypeEnum.YOLOV5_TXT, LabelFormatTypeEnum.COCO_JSON, LabelFormatTypeEnum.VOC_XML]:
            split_ratio = dataset_data.get("ratio", default_ratio)
        else:
            split_ratio = default_ratio

        train_ratio = float(split_ratio.get("train", 0))
        valid_ratio = float(split_ratio.get("valid", 0))
        test_ratio = float(split_ratio.get("test", 0))
        if (train_ratio + valid_ratio + test_ratio != 1) or not (1 >= train_ratio >= valid_ratio >= test_ratio >= 0):
            raise BadRequestException(gettext("split ratio error"))

        # 创建一条数据集记录
        dataset_id = str(uuid4())
        dataset = DataSetModel(
            id=dataset_id,
            name=dataset_data.get("name"),
            version=dataset_data.get("version"),
            description=dataset_data.get("description"),
            data_type=dataset_data.get("data_type"),
            annotation_type=dataset_data.get("annotation_type"),
            label_format=dataset_data.get("label_format"),
            dataset_type=dataset_data.get("dataset_type"),
            import_method=dataset_data.get("import_method", ImportMethodEnum.PUBLISH),
            publish_method=dataset_data.get("publish_method"),
            is_publish=True,
            dataset_file_path=file_storage.path_release(file_storage.join(config.DATASET_DIR, dataset_id)),
            user_name=user_name,
            user_id=user_id,
            space_id=space_id,
        )

        # 生成数据集文件
        generate_dataset_file(dataset, annotation_task, split_ratio)

        dataset_data = DataSetSchema().dump(dataset).data
        # 获取数据集下所有文件数
        dataset_file_list, label_file_list = get_dataset_label_files(dataset_data, dataset.dataset_file_path)
        dataset.data_number = len(dataset_file_list) + len(label_file_list)
        session.add(dataset)
        session.flush()
        LOG.info("{} project created ! ".format(dataset.name))
    return DataSetSchema().dump(dataset).data, 201


def collect_annotation_image_view(space_id, annotation_task_id, picture_index):
    current_user = get_current_user()
    user_id = current_user.id
    annotation_info, _ = AnnotationFilesSchema(exclude=("id")).load(request.get_json())
    with sqlalchemy_session() as session:
        annotation_picture = (
            session.query(AnnotationFilesModel)
            .filter(
                AnnotationFilesModel.annotation_task_id == annotation_task_id,
                AnnotationFilesModel.index == picture_index,
            )
            .first()
        )
        annotation_picture.collected = annotation_info["collected"]
        if annotation_picture.collected == "True":
            collect_annotation_image(space_id, annotation_task_id, picture_index)
        elif annotation_picture.collected == "False":
            remove_collect_list(space_id, annotation_task_id, annotation_picture.index)
        session.add(annotation_picture)
        return AnnotationFilesSchema().dump(annotation_picture).data, 200


def ocr_algorithm_view(space_id, annotation_task_id):
    current_user = get_current_user()
    user_id = current_user.id
    annotation_info, _ = AnnotationInfoSchema(exclude=("id")).load(request.get_json())
    return ocr_algorithm(space_id, annotation_task_id, annotation_info)


def list_annotation_datasets_view(space_id):
    datasets = list_annotation_datasets(space_id)
    if not datasets:
        return []
    return datasets
