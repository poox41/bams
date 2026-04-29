import logging
from app.blob.service import confirm_frontend_upload_file, get_single_file_detail
from app.utils import file_storage
from app.config.common import config
from app.model_repo.models import ModelSourceTypeEnum, PTModelFileTypeEnum, PTModelFileTypeEnum
from app.model_repo.ai_framework.base import BaseModelRepoSVC
from flask_babel import lazy_gettext as gettext

from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException


class PyTorchModelSVC(BaseModelRepoSVC):
    def __init__(self, obj=None) -> None:
        super().__init__(obj)
        self.platform = "pytorch_libtorch"  # triton依赖参数

    def create_from_local(self):
        """本地导入创建pytorch版本记录"""
        # 检查model_file_type是否支持
        if self.model.model_file_type not in [PTModelFileTypeEnum.TorchScript, PTModelFileTypeEnum.Origin]:
            raise BadRequestException(gettext("model repo not support this model file type"))

    def create_from_training(self):
        """训练导入创建pytorch版本记录"""
        if self.model.model_file_type not in [PTModelFileTypeEnum.TorchScript, PTModelFileTypeEnum.Origin]:
            raise BadRequestException(gettext("model repo not support this model file type"))

    def search_model_file(self, search_path, model_file_type):
        """搜索模型文件"""
        if model_file_type == PTModelFileTypeEnum.Origin:
            search_model_name = "model.pt"
            search_second_name = ""
        else:
            search_model_name = "model.torchscript.pt"
            search_second_name = "model.pt"
        target_path = ""
        for i in file_storage.list_dir_tree(search_path, file_type="file"):
            if search_model_name in i:
                logging.warning("search path {} {}".format(i, file_storage.join(search_path, i)))
                target_path = file_storage.path_release(file_storage.join(search_path, i.strip("/")))
                break

            if search_second_name and search_second_name in i and not target_path:
                logging.warning("search path {} {}".format(i, file_storage.join(search_path, i)))
                target_path = file_storage.path_release(file_storage.join(search_path, i.strip("/")))
        if target_path:
            return target_path, ""
        return "", f"没有找到名称'{search_model_name}'的文件"

    def rename_model_file(self):
        """模型文件重命名"""
        if self.model.model_upload_path:
            path = self.model.model_upload_path
        else:
            path = get_single_file_detail(self.model.model_upload_id)["file_path"]
        model_suffix_name = [".pt", ".pth"]
        model_origin_name = file_storage.basename(path)
        for suffix in model_suffix_name:
            if model_origin_name.endswith(suffix):
                return f"model{suffix}"
        else:
            raise BadRequestException(gettext("model file suffix must in 'pt、pth'").format(model_origin_name))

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
            raise BadRequestException(gettext("tag file suffix must in 'txt'").format(model_origin_name))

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

    def copy_model_to_triton_workspace(self, model_ver_path):
        """模型文件copy到推理工作区"""
        file_storage.copy(self.model.model_upload_path, file_storage.join(model_ver_path, "model.pt"))
