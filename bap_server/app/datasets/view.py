import logging
import os
from uuid import uuid4

from flask import request
from flask_babel import lazy_gettext as gettext

from app.auth.auth import get_current_user, require_space_member
from app.blob.service import get_public_path, gen_download_file_url
from app.config.common import config
from app.datasets.models import DataSetAddress, DataSetModel, ImportMethodEnum
from app.datasets.schema import DataSetSchema, DataSetAddressSchema
from app.datasets.service import (
    list_datasets,
    get_dataset,
    check_dateset_exists_by_name_version,
    list_datasets_version,
    download_dataset_file,
    async_move_dataset_file,
    get_dataset_label_files,
    listdir_dataset_files,
    check_dateset_data_type,
    list_all_datasets,
    list_all_datasets_version,
)
from app.space.space import get_space
from app.storage.database import sqlalchemy_session
from app.utils import file_storage
from app.utils.api_exception import NotFoundException, ConflictException
from app.utils.common import FlaskThread

LOG = logging.getLogger(__name__)


def list_datasets_view(space_id):
    name = request.args.get("name")
    search_mode = request.args.get("search_mode")
    datasets = list_datasets(space_id, name, search_mode)
    if not datasets:
        return []
    return datasets


def list_all_datasets_view(space_id):
    datasets = list_all_datasets(space_id)
    if not datasets:
        return []
    return datasets


def list_all_datasets_version_view(space_id):
    name = request.args.get("name")
    datasets = list_all_datasets_version(space_id, name)
    if not datasets:
        return []
    return datasets


def list_datasets_version_view(space_id):
    name = request.args.get("name")
    version = request.args.get("version")
    search_mode = request.args.get("search_mode")
    return list_datasets_version(space_id, name, version, search_mode)


def create_dataset_view(space_id):
    require_space_member(space_id)
    current_user = get_current_user()
    user_name = current_user.name
    user_id = current_user.id
    dataset_data, _ = DataSetSchema(exclude=("id")).load(request.get_json())
    with sqlalchemy_session() as session:
        name = dataset_data.get("name")
        version = dataset_data.get("version")
        # 默认为训练数据集
        if not (name and version):
            raise ConflictException(
                gettext("dataset with name {} and version {} can not be null").format(name, version)
            )
        if check_dateset_exists_by_name_version(space_id, name, version):
            raise ConflictException(
                gettext("  dataset with name {} and version {} already exists ").format(name, version)
            )
        if not dataset_data.get("dataset_file_path"):
            raise ConflictException(gettext("dataset with dataset_file_path can not be null"))
        dataset_path = get_public_path(dataset_data.get("dataset_file_path"))
        # 获取真实目录去做图片处理
        source_dataset_path = file_storage.path_hijack(dataset_path)
        # 去除隐藏文件、文件夹,同名文件去重,非指定数据类型文件,非指定文件夹的文件,非约定标注格式的文件
        dataset_file_list, label_file_list = get_dataset_label_files(dataset_data, source_dataset_path)

        # 校验数据集文件是否和数据类型一致
        data_type_set = set([file.split(".")[-1] for file in dataset_file_list])
        check_dateset_data_type(data_type_set, dataset_data.get("data_type"))
        file_list = [file.replace(source_dataset_path,"") for file in dataset_file_list + label_file_list]

        data_number = len(file_list)
        # 获取数据集下 images：train、vail、test 文件夹下的原始文件 获取文件数量
        # 将源数据归档到数据集目录中
        dataset_id = str(uuid4())
        real_dataset_file_path = file_storage.join(config.DATASET_DIR, dataset_id)
        if not file_storage.exists(real_dataset_file_path):
            file_storage.makedirs(real_dataset_file_path)
        dataset = DataSetModel(
            id=dataset_id,
            name=dataset_data.get("name"),
            version=str(dataset_data.get("version")).lower(),
            description=dataset_data.get("description"),
            data_type=dataset_data.get("data_type"),
            annotation_type=dataset_data.get("annotation_type"),
            label_format=dataset_data.get("label_format"),
            import_method=dataset_data.get("import_method", ImportMethodEnum.UPLOAD),
            dataset_file_path=file_storage.path_release(real_dataset_file_path),
            data_number=data_number,
            user_name=user_name,
            user_id=user_id,
            space_id=space_id,
        )
        session.add(dataset)
        # 异步创建缩略图
        # 归档数据到数据集文件夹
        p = FlaskThread(target=async_move_dataset_file, args=(source_dataset_path, real_dataset_file_path, file_list, dataset_id))
        p.daemon = True
        p.start()
        session.flush()
        LOG.info("{} project created ! ".format(dataset.name))
        return {"data": DataSetSchema().dump(dataset).data}, 201


def get_dataset_view(space_id, dataset_id):
    dataset = get_dataset(space_id, dataset_id)
    dataset_data = DataSetSchema().dump(dataset).data
    if not dataset_data:
        return {}
    # 开放式，展示用户上传数据集 格式文件下的所有文件(除隐藏文件和子文件夹)
    dataset_file_list, label_file_list = get_dataset_label_files(dataset_data, dataset.dataset_file_path)
    dataset_data["dataset_file_list"] = listdir_dataset_files(dataset_id, dataset_file_list)
    dataset_data["label_file_list"] = listdir_dataset_files(dataset_id, label_file_list)
    return {"data": dataset_data}


def update_dataset_view(space_id, dataset_id):
    dataset_data, _ = DataSetSchema(exclude=("id")).load(request.get_json())
    with sqlalchemy_session() as session:
        dataset = (
            session.query(DataSetModel).filter(DataSetModel.space_id == space_id, DataSetModel.id == dataset_id).first()
        )
        if not dataset:
            raise NotFoundException(gettext("dataset with id {} does not exists").format(dataset_id))
        if dataset_data.get("name"):
            if dataset_data.get("name") != dataset.name:
                if check_dateset_exists_by_name_version(
                    space_id, dataset_data.get("name"), dataset_data.get("version")
                ):
                    raise ConflictException(
                        gettext("dataset with name {} does exists").format(dataset_data.get("name"))
                    )
                dataset.name = dataset_data.get("name")
        if dataset_data.get("description"):
            dataset.description = dataset_data.get("description")
        if dataset_data.get("data_type"):
            dataset.data_type = dataset_data.get("data_type")
        if dataset_data.get("import_method"):
            dataset.import_method = dataset_data.get("import_method")
        if dataset_data.get("dataset_file_path"):
            dataset_paths = dataset_data.get("dataset_file_path").split(";")
            file_path = []
            space = ""
            for dataset_path in dataset_paths:
                if not dataset_path.startswith(config.DATA_STORAGE_PATH):
                    space = space if space else get_space(space_id)
                    dataset_path = (
                        config.DATA_STORAGE_PATH
                        + "/"
                        + space.name
                        + ("" if dataset_path.startswith("/") else "/")
                        + dataset_path
                    )
                if not os.path.exists(dataset_path):
                    raise NotFoundException(gettext("dataset path {} does not exists").format(dataset_path))
                file_path.append(dataset_path)
            dataset.dataset_file_path = ";".join(file_path)

        session.add(dataset)
        return DataSetSchema().dump(dataset).data, 200


def delete_dataset_version_view(space_id, dataset_id):
    with sqlalchemy_session() as session:
        dataset = (
            session.query(DataSetModel).filter(DataSetModel.space_id == space_id, DataSetModel.id == dataset_id).first()
        )
        if dataset:
            dataset_tmp_dir = file_storage.join(config.TEMP_IMG_DIR, dataset.id)
            file_storage.delete(dataset_tmp_dir, ignore_errors=True)
            file_storage.delete(dataset.dataset_file_path, ignore_errors=True)
            dataset.delete()

    return {}, 200


def delete_dataset_view(space_id):
    name = request.args.get("name", "")
    with sqlalchemy_session() as session:
        dataset_list = (
            session.query(DataSetModel).filter(DataSetModel.space_id == space_id, DataSetModel.name == name).all()
        )
        if dataset_list:
            # 清除数据集临时文件夹
            for dataset in dataset_list:
                dataset_tmp_dir = file_storage.join(config.TEMP_IMG_DIR, dataset.id)
                file_storage.delete(dataset_tmp_dir, ignore_errors=True)
                file_storage.delete(dataset.dataset_file_path, ignore_errors=True)
                dataset.delete()
    return {}, 200


def download_dataset_file_view(space_id, dataset_id):
    dataset_file, dataset_name = download_dataset_file(space_id, dataset_id)
    # 返回下载路由
    download_url = gen_download_file_url(dataset_file)
    return {"data": {"download_url": download_url}}, 200
