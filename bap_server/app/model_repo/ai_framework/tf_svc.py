import uuid

from jinja2 import pass_context
from app.config.common import config
from app.model_repo.models import ModelRepoVersionModel, ModelSourceTypeEnum, PTModelFileTypeEnum, TFModelFileTypeEnum
from app.model_repo.ai_framework import BaseModelRepoSVC
from app.storage.database import sqlalchemy_query, sqlalchemy_session
from app.blob.service import get_files_detail, confirm_frontend_upload_file, get_single_file_detail
from flask_babel import lazy_gettext as gettext
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException


class TensorFlowModelSVC(BaseModelRepoSVC):
    def __init__(self, obj=None) -> None:
        super().__init__(obj)
        self.platform = "tensorflow_savedmodel"  # triton依赖参数

    def create(self, repo_id, schema_data):
        if schema_data.get("model_source") == ModelSourceTypeEnum.Local:
            self._create_from_local()
        elif schema_data.get("model_source") == ModelSourceTypeEnum.Training:
            self._create_from_training()
        super(TensorFlowModelSVC, self).create(repo_id, schema_data)

    def create_from_local(self):
        """本地导入创建pytorch版本记录"""
        # 检查model_file_type是否支持
        if self.model.model_file_type not in [TFModelFileTypeEnum.SavedModel]:
            raise BadRequestException(gettext("model repo not support this model file type"))

    def create_from_train(self):
        """训练导入创建pytorch版本记录"""
        # 检查model_file_type是否支持
        if self.model.model_file_type not in [TFModelFileTypeEnum.SavedModel]:
            raise BadRequestException(gettext("model repo not support this model file type"))

    def search_model_file(self, search_path, model_file_type):
        """搜索模型文件"""
        search_model_name = "savedmodel"
        if model_file_type == TFModelFileTypeEnum.SavedModel:
            for i in file_storage.list_dir_tree(search_path):
                if search_model_name in i.lower():
                    return file_storage.path_release(file_storage.join(search_path, i.strip("/"))), ""
            else:
                return "", f"没有找到名称'{search_model_name}'的目录"
        else:
            raise NotFoundException(gettext("not support this model file type"))

    def search_tag_file(self, search_path, model_file_type):
        """搜索标签文件"""
        search_model_name = "labels.txt"
        for i in file_storage.list_dir_tree(search_path, file_type="file"):
            if search_model_name in i.lower():
                return i, ""
        else:
            return "", f"没有找到名称'{search_model_name}'的文件"

    def process_delete_model(self):
        pass

    def confirm_upload_file_path(self):
        """tensorflow文件处理"""
        super().confirm_upload_file_path()
        if self.model.model_upload_id:
            # 解压目录
            file_storage.unpack(
                self.model.model_upload_path, file_storage.join(self.model.model_ver_path, "savedmodel")
            )
            # TODO 检查savedmodel

    def rename_tag_file(self):
        """标签文件重命名"""
        if self.model.tag_upload_path:
            path = self.model.tag_upload_path
        else:
            path = get_single_file_detail(self.model.tag_upload_id)["file_path"]
        model_suffix_name = [".txt"]
        model_origin_name = file_storage.basename(path)
        for suffix in model_suffix_name:
            if model_origin_name.endswith(suffix):
                return f"labels{suffix}"
        else:
            raise BadRequestException(gettext("tag file suffix must in 'txt'"))

    def rename_model_file(self):
        """模型文件重命名"""
        if self.model.model_upload_path:
            path = self.model.model_upload_path
        else:
            path = get_single_file_detail(self.model.model_upload_id)["file_path"]
        model_suffix_name = [".zip"]
        model_origin_name = file_storage.basename(path)
        for suffix in model_suffix_name:
            if model_origin_name.endswith(suffix):
                return f"savedmodel{suffix}"
        else:
            raise BadRequestException(gettext("model file suffix must in 'zip'"))

    def copy_model_to_triton_workspace(self, model_ver_path):
        """模型文件copy到推理工作区"""
        savedmodel_path = self.model.model_upload_path.strip(".zip")
        file_storage.copy_dir(savedmodel_path, file_storage.join(model_ver_path, "model.savedmodel"))
