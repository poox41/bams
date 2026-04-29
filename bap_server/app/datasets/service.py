import logging
import os.path

from flask_babel import lazy_gettext as gettext
from orderedset import OrderedSet
from sqlalchemy import func, distinct

from app.blob.service import gen_download_file_url
from app.config.common import config
from app.datasets.models import (
    DataSetModel,
    SearchModeEnum,
    LabelFormatTypeEnum,
)
from app.datasets.schema import DataSetSchema
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, NotFoundException
from app.utils.common import PaginationHandler, zip_dir, zip_file
from app.utils.image_tools import (
    get_pic_thumbnail_path,
    convert_tif2jpg,
    DataTypeEnum,
    IMAGE_SUFFIX,
    batch_async_cp_file_only,
    convert_pic_thumbnail,
)

LOG = logging.getLogger(__name__)


def list_datasets(space_id, name, search_mode):
    with sqlalchemy_session() as session:
        if name:

            if search_mode == SearchModeEnum.LIKE:
                name_obj = (
                    session.query(DataSetModel.name)
                    .filter(
                        DataSetModel.space_id == space_id,
                        DataSetModel.name.ilike("%{}%".format(name.replace("%", "\%"))),
                    )
                    .group_by(DataSetModel.name)
                    .order_by(func.max(DataSetModel.updated_at).desc())
                )
            else:
                name_obj = (
                    session.query(DataSetModel.name)
                    .filter(DataSetModel.space_id == space_id, DataSetModel.name == name)
                    .group_by(DataSetModel.name)
                    .order_by(func.max(DataSetModel.updated_at).desc())
                )
        else:
            name_obj = (
                session.query(DataSetModel.name)
                .filter(DataSetModel.space_id == space_id)
                .group_by(DataSetModel.name)
                .order_by(func.max(DataSetModel.updated_at).desc())
            )
        q = PaginationHandler(name_obj)
        if not q.data:
            return q
        name_list = list(zip(*q.data))[0]
        datasets = (
            session.query(DataSetModel)
            .filter(DataSetModel.space_id == space_id, DataSetModel.name.in_(name_list))
            .order_by(DataSetModel.name, DataSetModel.updated_at.desc())
            .all()
        )
        datas_dic = {}
        for dataset in datasets:
            if not datas_dic.get(dataset.name):
                datas_dic[dataset.name] = []
            # 提取最近的两个版本显示
            if len(datas_dic[dataset.name]) < 2:
                datas_dic.get(dataset.name).append(DataSetSchema(exclude=("is_preset",)).dump(dataset).data)
        q.data = []
        for name in name_list:
            q.data.append(dict(dataset_name=name, version_datas=datas_dic.get(name)))
        return q


def list_all_datasets(space_id):
    with sqlalchemy_session() as session:
        datasets = (
            session.query(distinct(DataSetModel.name))
            .filter(DataSetModel.space_id == space_id)
            .group_by(DataSetModel.name)
            .order_by(func.max(DataSetModel.updated_at).desc())
            .all()
        )
        return [{"name": dataset[0]} for dataset in datasets]


def list_all_datasets_version(space_id, name):
    with sqlalchemy_session() as session:
        datasets = (
            session.query(DataSetModel.id, DataSetModel.version)
            .filter(DataSetModel.space_id == space_id, DataSetModel.name == name)
            .group_by(DataSetModel.id, DataSetModel.version)
            .order_by(DataSetModel.version)
            .all()
        )
        return [{"id": dataset[0], "name": dataset[1]} for dataset in datasets]


def list_datasets_version(space_id, name, version, search_mode):
    with sqlalchemy_session() as session:
        if version:
            if search_mode == SearchModeEnum.LIKE:
                datasets = (
                    session.query(DataSetModel)
                    .filter(
                        DataSetModel.space_id == space_id,
                        DataSetModel.name == name,
                        DataSetModel.version.like("%{}%".format(version.replace("%", "\%"))),
                    )
                    .order_by(DataSetModel.name, DataSetModel.updated_at.desc())
                    .all()
                )
            else:
                datasets = (
                    session.query(DataSetModel)
                    .filter(
                        DataSetModel.space_id == space_id, DataSetModel.name == name, DataSetModel.version == version
                    )
                    .order_by(DataSetModel.name, DataSetModel.updated_at.desc())
                    .all()
                )

        else:
            datasets = (
                session.query(DataSetModel)
                .filter(DataSetModel.space_id == space_id, DataSetModel.name == name)
                .order_by(DataSetModel.name, DataSetModel.updated_at.desc())
                .all()
            )
        data = PaginationHandler(datasets)

        return data


def get_dataset(space_id, dataset_id):
    with sqlalchemy_session() as session:
        dataset = (
            session.query(DataSetModel).filter(DataSetModel.id == dataset_id, DataSetModel.space_id == space_id).first()
        )
        return dataset


def check_dateset_exists_by_name_version(space_id, name, version):
    with sqlalchemy_session() as session:
        dataset = (
            session.query(DataSetModel)
            .filter(DataSetModel.name == name, DataSetModel.version == version, DataSetModel.space_id == space_id)
            .first()
        )
        return True if dataset else False


def delete_space_dataset(space_id):
    with sqlalchemy_session() as session:
        datasets = session.query(DataSetModel).filter(DataSetModel.space_id == space_id).all()
        for dataset in datasets:
            dataset.delete()
            session.add(dataset)
        session.flush()


def get_pre_dataset():
    with sqlalchemy_session() as session:
        datasets = (
            session.query(DataSetModel)
            .filter(DataSetModel.owner_name == "admin", DataSetModel.is_preset == True)
            .order_by(DataSetModel.updated_at.desc())
            .all()
        )
        return datasets


def async_move_dataset_file(source_dataset_path, real_dataset_file_path, file_list, dataset_id):
    """异步创建缩略图"""
    if file_storage.storage_type() == "nfs":
        for file_path in file_list:
            # 批量复制文件
            os.makedirs(real_dataset_file_path, exist_ok=True)
            source_file_path = source_dataset_path.rstrip("/") + file_path
            dst_file_path = real_dataset_file_path.rstrip("/") + file_path
            dst_dir = "/".join(dst_file_path.split("/")[:-1])
            os.makedirs(dst_dir, exist_ok=True)
            batch_async_cp_file_only(source_file_path, dst_file_path).wait()
            # 批量生成缩略图
            suffix = file_storage.basename(dst_file_path).split(".")[-1]
            if suffix in IMAGE_SUFFIX:
                filename = ".".join(file_storage.basename(dst_file_path).split(".")[:-1]) + ".jpg"
                convert_pic_thumbnail(dataset_id, dst_file_path, filename).wait()


def check_dateset_data_type(data_type_set, data_type):
    file_type_list = DataTypeEnum.value_label.get(data_type, [])
    intersection = set(file_type_list) & data_type_set
    if not intersection:
        raise BadRequestException(gettext("the dataset content does not match the data type"))


def get_dataset_label_files(dataset_data, dataset_file_path):
    # 获取数据集文件夹下，对应标注资源的文件，数据集下的所有文件 除隐藏文件
    dataset_files = []
    label_files = []
    # 列出所有文件
    file_list = file_storage.list_dir_tree(path=dataset_file_path, file_type=None)
    dir_list = file_storage.list_dir_tree(path=dataset_file_path)
    # IMAGE_FOLDER 标注类型记录第一层目录作为标签
    if dataset_data.get("label_format") == LabelFormatTypeEnum.IMAGE_FOLDER and dataset_file_path.startswith(config.DATASET_DIR):
        label_file_path = file_storage.join(dataset_file_path, "labels.txt")
        if not file_storage.exists(label_file_path):
            dir_name_list = []
            for dir_path in dir_list:
                release_file_path = dir_path.replace(dataset_file_path, "").strip("/")
                # 只检索第一层目录
                if release_file_path.split("/")[-1].startswith("."):
                    # 过滤隐藏文件
                    continue
                if file_storage.isdir(dir_path):
                    dir_name_list.append(release_file_path)
            with open(file_storage.path_hijack(label_file_path), "w+", encoding="utf-8") as f:
                for dir_name in list(OrderedSet(dir_name_list)):
                    f.write(dir_name + "\n")
            label_files.append(file_storage.path_release(label_file_path))
    for file_path in file_list:
        # 区分标注文件路径
        # 过滤文件路径
        release_file_path = file_path.replace(dataset_file_path, "").strip("/")

        # IMAGE_FOLDER 匹配的文件都为数据源
        if dataset_data.get("label_format") == LabelFormatTypeEnum.IMAGE_FOLDER:
            # 只检索第一层目录
            if release_file_path.split("/")[-1].startswith(".") or file_storage.isdir(file_path):
                # 过滤隐藏文件和文件夹
                continue
            elif release_file_path.endswith("labels.txt"):
                # yaml 标注文件
                label_files.append(file_path)
            elif (
                dataset_data.get("data_type") == DataTypeEnum.IMG_FILE
                and release_file_path.split(".")[-1] in DataTypeEnum.value_label[DataTypeEnum.IMG_FILE]
            ):
                dataset_files.append(file_path)
            elif (
                dataset_data.get("data_type") == DataTypeEnum.VIDEO_FILE
                and release_file_path.split(".")[-1] in DataTypeEnum.value_label[DataTypeEnum.VIDEO_FILE]
            ):
                dataset_files.append(file_path)
            elif (
                dataset_data.get("data_type") == DataTypeEnum.TEXT_FILE
                and release_file_path.split(".")[-1] in DataTypeEnum.value_label[DataTypeEnum.TEXT_FILE]
            ):
                dataset_files.append(file_path)
            elif (
                dataset_data.get("data_type") == DataTypeEnum.AUDIO_FILE
                and release_file_path.split(".")[-1] in DataTypeEnum.value_label[DataTypeEnum.AUDIO_FILE]
            ):
                dataset_files.append(file_path)
            else:
                continue
        elif dataset_data.get("label_format") == LabelFormatTypeEnum.VOC2017_TXT:
            # voc2017
            if release_file_path.split("/")[-1].startswith(".") or file_storage.isdir(file_path):
                # 过滤隐藏文件和文件夹
                continue
            elif release_file_path.find("JPEGImages") > -1:
                dataset_files.append(file_path)
            elif release_file_path.endswith(".txt") or release_file_path.endswith(".xml"):
                label_files.append(file_path)
        else:
            if release_file_path.split("/")[-1].startswith(".") or file_storage.isdir(file_path):
                # 过滤隐藏文件和文件夹
                continue
            elif release_file_path.split("/")[0] not in ("labels", "images"):
                # 获取非/labels，/datasets 开头的.yaml和 labels.txt结尾的文件
                if dataset_data.get("label_format") == LabelFormatTypeEnum.YOLOV5_TXT and release_file_path.endswith(
                    ".yaml"
                ):
                    label_files.append(file_path)
                elif release_file_path.endswith("labels.txt"):
                    # yaml 标注文件
                    label_files.append(file_path)
                else:
                    continue
            elif release_file_path.startswith("labels"):
                # 标注文件夹,过滤指定标注类型的文件
                if (
                    dataset_data.get("label_format") == LabelFormatTypeEnum.YOLOV5_TXT
                    and release_file_path.split(".")[-1]
                    in LabelFormatTypeEnum.value_label[LabelFormatTypeEnum.YOLOV5_TXT]
                ):
                    label_files.append(file_path)
                elif (
                    dataset_data.get("label_format") == LabelFormatTypeEnum.COCO_JSON
                    and release_file_path.split(".")[-1]
                    in LabelFormatTypeEnum.value_label[LabelFormatTypeEnum.COCO_JSON]
                ):
                    label_files.append(file_path)
                elif (
                    dataset_data.get("label_format") == LabelFormatTypeEnum.VOC_XML
                    and release_file_path.split(".")[-1] in LabelFormatTypeEnum.value_label[LabelFormatTypeEnum.VOC_XML]
                ):
                    label_files.append(file_path)
                # elif (
                #     dataset_data.get("label_format") == LabelFormatTypeEnum.IMAGE_FOLDER
                #     and release_file_path.split(".")[-1]
                #     in LabelFormatTypeEnum.value_label[LabelFormatTypeEnum.IMAGE_FOLDER]
                # ):
                #     label_files.append(file_path)
                else:
                    continue
            elif release_file_path.startswith("images"):
                # 数据集文件夹过滤非该数据类型的文件
                if (
                    dataset_data.get("data_type") == DataTypeEnum.IMG_FILE
                    and release_file_path.split(".")[-1] in DataTypeEnum.value_label[DataTypeEnum.IMG_FILE]
                ):
                    dataset_files.append(file_path)
                elif (
                    dataset_data.get("data_type") == DataTypeEnum.VIDEO_FILE
                    and release_file_path.split(".")[-1] in DataTypeEnum.value_label[DataTypeEnum.VIDEO_FILE]
                ):
                    dataset_files.append(file_path)
                elif (
                    dataset_data.get("data_type") == DataTypeEnum.TEXT_FILE
                    and release_file_path.split(".")[-1] in DataTypeEnum.value_label[DataTypeEnum.TEXT_FILE]
                ):
                    dataset_files.append(file_path)
                elif (
                    dataset_data.get("data_type") == DataTypeEnum.AUDIO_FILE
                    and release_file_path.split(".")[-1] in DataTypeEnum.value_label[DataTypeEnum.AUDIO_FILE]
                ):
                    dataset_files.append(file_path)
                else:
                    continue

    return dataset_files, label_files


def get_convert_file_path(dataset_id, path, file_name):
    dst_path = file_storage.join(config.TEMP_IMG_DIR, dataset_id, file_name.lstrip("/").replace(".tif", ".jpg"))
    if file_storage.exists(dst_path):
        return dst_path
    if path.split("/")[-1].endswith("tif") and not file_storage.exists(dst_path):
        convert_tif2jpg(path, dst_path)
        return dst_path
    else:
        return path


def listdir_dataset_files(dataset_id, file_path_list: list):
    dataset_files = []
    for file_path in file_path_list:
        file_name = file_path.split("/")[-1]
        real_dataset_file_path = file_storage.join(config.DATASET_DIR, dataset_id, file_path.lstrip("/"))
        file_dir = dict(
            file_name=file_name,
            # 转jpg的路径
            file_url=gen_download_file_url(get_convert_file_path(dataset_id, real_dataset_file_path, file_name)),
            # 缩略图路径
            thumbnail_url=gen_download_file_url(get_pic_thumbnail_path(dataset_id, file_name))
            if file_name.split(".")[-1] in IMAGE_SUFFIX
            else "",
        )
        dataset_files.append(file_dir)
    return dataset_files


def non_coco_json_files(dataset_file_path):
    """
    找出非COCO标注文件的多余文件
    """
    file_list = file_storage.list_dir_tree(path=dataset_file_path, file_type=None)
    non_files = [
        file
        for file in file_list
        if file.split(".")[-1] not in LabelFormatTypeEnum.value_label[LabelFormatTypeEnum.COCO_JSON]
    ]
    return non_files


def non_yolov5_txt_files(dataset_file_path):
    """
    找出非yolov5标注文件的多余文件
    """
    file_list = file_storage.list_dir_tree(path=dataset_file_path, file_type=None)
    non_files = [
        file
        for file in file_list
        if file.split(".")[-1] not in LabelFormatTypeEnum.value_label[LabelFormatTypeEnum.YOLOV5_TXT]
    ]
    return non_files


def not_in_voc2017_txt_files(dataset_file_path):
    """
    找出非voc2017标注文件的多余文件
    """
    file_list = file_storage.list_dir_tree(path=dataset_file_path, file_type=None)
    non_files = [
        file
        for file in file_list
        if file.split(".")[-1] not in LabelFormatTypeEnum.value_label[LabelFormatTypeEnum.VOC2017_TXT]
    ]
    return non_files


def non_voc_xml_files(dataset_file_path):
    """
    找出非yolov5标注文件的多余文件
    """
    file_list = file_storage.list_dir_tree(path=dataset_file_path, file_type=None)
    non_files = [
        file
        for file in file_list
        if file.split(".")[-1] not in LabelFormatTypeEnum.value_label[LabelFormatTypeEnum.VOC_XML]
    ]
    return non_files


def non_voc_image_folder(dataset_file_path):
    """
    找出非yolov5标注文件的多余文件,去除所有文件，只保留文件夹结构
    """
    file_list = file_storage.list_dir_tree(path=dataset_file_path, file_type=None)
    non_files = [
        file
        for file in file_list
        if file.strip("/") != "labels.txt"
    ]
    return non_files


def download_dataset_file(space_id, dataset_id, need_zip=True):
    """
    下载数据集标注文件
    """
    # 获取数据集的文件存储路径
    with sqlalchemy_session() as session:
        dataset = (
            session.query(DataSetModel).filter(DataSetModel.id == dataset_id, DataSetModel.space_id == space_id).first()
        )

    dataset_file_path = dataset.dataset_file_path
    if not file_storage.exists(dataset_file_path):
        raise NotFoundException(gettext("dataset path {} does not exists").format(dataset_file_path))

    # 将文件压缩为zip临时文件，并返回
    dataset_tmp_labels_dir = file_storage.join(file_storage.join(config.TEMP_IMG_DIR, dataset.id), "labels")

    # 依据标注类型过去文件
    non_files = []
    if dataset.data_type == DataTypeEnum.IMG_FILE:
        if dataset.label_format == LabelFormatTypeEnum.YOLOV5_TXT:
            non_files = non_yolov5_txt_files(dataset_file_path)
        elif dataset.label_format == LabelFormatTypeEnum.COCO_JSON:
            non_files = non_coco_json_files(dataset_file_path)
        elif dataset.label_format == LabelFormatTypeEnum.VOC_XML:
            non_files = non_voc_xml_files(dataset_file_path)
        elif dataset.label_format == LabelFormatTypeEnum.IMAGE_FOLDER:
            non_files = non_voc_image_folder(dataset_file_path)
        elif dataset.label_format == LabelFormatTypeEnum.VOC2017_TXT:
            non_files = not_in_voc2017_txt_files(dataset_file_path)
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

    file = dataset.name + ".zip"
    if not file_storage.exists(dataset_tmp_labels_dir):
        file_storage.makedirs(dataset_tmp_labels_dir)
    tmp_file = file_storage.join(dataset_tmp_labels_dir, file)

    if need_zip:
        if dataset.label_format == LabelFormatTypeEnum.IMAGE_FOLDER:
            file_path = file_storage.path_hijack(file_storage.join(dataset_file_path, "labels.txt"))
            zip_file(file_path, tmp_file)
        else:
            if dataset.label_format == LabelFormatTypeEnum.VOC2017_TXT:
                zip_dir(dataset_file_path, tmp_file, exclude_file=non_files, exclude_dir="JPEGImages")
            else:
                zip_dir(dataset_file_path, tmp_file, exclude_file=non_files, exclude_dir="images")
    else:
        tmp_file = None
    return tmp_file, dataset.name
