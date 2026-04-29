import json
from uuid import uuid4

import pystache
from app.model_repo.model_settings import (
    PredictConfig,
    PredictConfigOutputParam,
    PredictConfigInputParam,
    check_model_setting,
)
from app.model_repo.utils import get_workspace_path
from app.trains_dev.models import TrainDevModel
from app.trains_dev.service import get_train
from app.utils import file_storage
from app.utils.common import get_attr
from app.storage.database import sqlalchemy_session, sqlalchemy_query
from app.utils.api_exception import BadRequestException, ConflictException, InternalServerError, NotFoundException
from app.utils.common import PaginationHandler
from app.blob.service import confirm_frontend_upload_file, get_single_file_detail
from app.blob.service import confirm_frontend_upload_file
from flask import g
from app.config.common import config
from app.model_repo.models import (
    ModelPredictServingModel,
    ModelRepoVersionModel,
    ModelRepoWSEnum,
    ModelSourceTypeEnum,
    ModelUploadFileEnum,
)
from flask_babel import lazy_gettext as gettext

PREDICT_PATH = "/predict"


class BaseModelRepoSVC:
    def __init__(self, obj=None) -> None:
        self.obj = obj
        if isinstance(obj, ModelRepoVersionModel):
            self.model = obj

    def create_model(self, repo_id, obj):
        """创建模型版本"""
        self.obj = obj
        if not repo_id:
            raise BadRequestException(gettext("need repo_id"))
        self.model = ModelRepoVersionModel()
        self.model.id = str(uuid4())
        self.model.ai_framework_id = get_attr(obj, "ai_framework_id")
        self.model.model_version = get_attr(obj, "model_version")
        self.model.model_source = get_attr(obj, "model_source")
        self.model.desc = get_attr(obj, "desc")
        self.model.model_repo_id = repo_id
        self.model.model_net = get_attr(obj, "model_net")
        self.model.train_task_id = get_attr(obj, "train_task_id", "")
        self.model.model_file_type = get_attr(obj, "model_file_type", "")
        self.model.model_upload_path = get_attr(obj, "model_upload_path")
        self.model.tag_upload_path = get_attr(obj, "tag_upload_path")
        self.model.setting_upload_path = get_attr(obj, "setting_upload_path")
        self.model.model_upload_id = get_attr(obj, "model_upload_id")
        self.model.tag_upload_id = get_attr(obj, "tag_upload_id")
        self.model.setting_upload_id = get_attr(obj, "setting_upload_id")
        self.model.ai_framework_type = get_attr(obj, "ai_framework_type")
        self.model.user_id = g.user.id
        self.model.username = g.user.username
        self.model.model_ver_path = get_workspace_path(repo_id, self.model.id, ModelRepoWSEnum.ModelVer)

        # 检查版本号是否重复
        if self.get_version_check():
            raise ConflictException(gettext("model version {} exists").format(self.model.model_version))

        file_storage.delete(self.model.model_ver_path, ignore_errors=True)
        file_storage.makedirs(self.model.model_ver_path)

        if self.model.model_source == ModelSourceTypeEnum.Local:
            self.create_from_local()
        elif self.model.model_source == ModelSourceTypeEnum.Training:
            train = get_train(self.model.train_task_id, show_status=False, show_file=False)
            if train:
                self.model.model_accuracy = train.model_accuracy
                self.model.model_precision = train.model_precision
            else:
                raise NotFoundException(gettext("trains with id {} does not exists").format(self.model.train_task_id))
            self.create_from_training()
        self.confirm_upload_file_path()
        with sqlalchemy_session() as session:
            # 模型路径处理
            self.model.model_ver_path = file_storage.path_release(self.model.model_ver_path)
            session.add(self.model)

    def delete_model(self):
        """删除版本"""
        # 删除版本记录
        if self.model.predict_status:
            raise BadRequestException(gettext("this model version has predict task"))
        self.process_delete_model()
        file_storage.delete(self.model.model_ver_path, ignore_errors=True)
        self.model.delete()

    def search_file(self, train_task_id, search_type, model_file_type):
        """搜索文件"""
        # 检查训练任务
        with sqlalchemy_query() as session:
            train = session.query(TrainDevModel).filter(TrainDevModel.id == train_task_id).first()
            if not train:
                raise NotFoundException(gettext("train not found"))
        path = train.output_result_path

        if search_type == ModelUploadFileEnum.Model:
            path, msg = self.search_model_file(path, model_file_type)
        elif search_type == ModelUploadFileEnum.Tag:
            path, msg = self.search_tag_file(path, model_file_type)
        elif search_type == ModelUploadFileEnum.Setting:
            path, msg = self.search_setting_file(path, model_file_type)
        else:
            return {"path": "", "msg": "not found search file type", "status": "failed"}
        result = {"path": path, "msg": msg, "status": "success" if path else "failed"}
        return result

    def delete_predict(self):
        """删除模型版本"""

    def create_from_training(self):
        """从训练任务创建模型"""
        raise InternalServerError("need implement this func")

    def create_from_local(self):
        """从本地创建模型"""
        raise InternalServerError("need implement this func")

    def get_version_check(self):
        """模型版本通用检查"""
        with sqlalchemy_query() as session:
            return (
                session.query(ModelRepoVersionModel)
                .filter(
                    ModelRepoVersionModel.model_repo_id == self.model.model_repo_id,
                    ModelRepoVersionModel.model_version == self.model.model_version,
                )
                .first()
            )

    def save_upload_file(self):
        """保存上传的文件"""
        # 指定当前版本文件的存储目录
        if self.model.setting_upload_id:
            self.model.setting_upload_path = confirm_frontend_upload_file(
                self.model.setting_upload_id, self.model.model_ver_path
            ).file_path

    def search_settings_file(self, search_path, model_file_type):
        """搜索标签文件"""
        search_model_name = "settings.txt"
        for i in file_storage.list_dir_tree(search_path, file_type="file"):
            if search_model_name in i.lower():
                return i, ""
        else:
            return "", f"没有找到名称'{search_model_name}'的文件"

    def confirm_upload_file_path(self):
        """修改pytorch文件的保存路径"""
        rename_model = self.rename_model_file()
        rename_tag = self.rename_tag_file()
        rename_setting = self.rename_setting_file()

        self.confirm_model_upload_path(rename_model)
        self.confirm_tag_upload_path(rename_tag)
        self.confirm_setting_upload_path(rename_setting)

    def confirm_model_upload_path(self, rename_model):
        """确认模型上传目录"""
        if self.model.model_upload_path:
            target_model_upload_path = file_storage.join(self.model.model_ver_path, rename_model)
            file_storage.copy(self.model.model_upload_path, target_model_upload_path)
            self.model.model_upload_path = target_model_upload_path

        if self.model.model_upload_id:
            self.model.model_upload_path = confirm_frontend_upload_file(
                self.model.model_upload_id, self.model.model_ver_path, filename=rename_model
            ).file_path

    def confirm_tag_upload_path(self, rename_tag):
        """确认标签文件上传目录"""

        if self.model.tag_upload_path:
            target_tag_upload_path = file_storage.join(self.model.model_ver_path, rename_tag)
            file_storage.copy(self.model.tag_upload_path, target_tag_upload_path)
            self.model.tag_upload_path = target_tag_upload_path

        if self.model.tag_upload_id:
            self.model.tag_upload_path = confirm_frontend_upload_file(
                self.model.tag_upload_id, self.model.model_ver_path, filename=rename_tag
            ).file_path

    def confirm_setting_upload_path(self, rename_setting):
        """确认配置文件上传目录"""

        if self.model.setting_upload_path:
            target_setting_upload_path = file_storage.join(self.model.model_ver_path, rename_setting)
            file_storage.copy(self.model.setting_upload_path, target_setting_upload_path)
            self.model.setting_upload_path = target_setting_upload_path

        if self.model.setting_upload_id:
            self.model.setting_upload_path = confirm_frontend_upload_file(
                self.model.setting_upload_id, self.model.model_ver_path, filename=rename_setting
            ).file_path

    def rename_setting_file(self):
        """配置文件重命名"""
        if self.model.setting_upload_path:
            path = self.model.setting_upload_path
        else:
            path = get_single_file_detail(self.model.setting_upload_id)["file_path"]
        model_origin_name = file_storage.basename(path)
        if not model_origin_name.endswith(".json"):
            raise BadRequestException(gettext("settings file suffix must in 'json'"))

        # 检查配置文件
        check_model_setting(path)

        return "settings.json"

    def triton_preprocess_create_predict(self, predict_server: ModelPredictServingModel):
        """triton框架创建推理服务前置处理"""
        predict_path = file_storage.join(PREDICT_PATH, predict_server.id)
        predict_server.predict_path = predict_path
        file_storage.delete(predict_path, ignore_errors=True)
        file_storage.makedirs(predict_path, ignore_errors=True)

        # 创建模型目录
        _model_path = file_storage.join(predict_path, "models")
        _model_version_path = file_storage.join(_model_path, "1")
        file_storage.makedirs(_model_path, ignore_errors=True)
        file_storage.makedirs(_model_version_path, ignore_errors=True)

        # 创建推理配置文件
        model_setting = check_model_setting(self.model.setting_upload_path)
        predict_server.setting = model_setting
        config_path = file_storage.join(_model_path, "config.pbtxt")
        with file_storage.write(config_path) as f:
            input_data = []
            output_data = []
            for i in model_setting["input"]:
                input_data.append(
                    pystache.render(
                        PredictConfigInputParam, {"data_type": i["data_type"], "dims": i["dims"], "name": i["name"]}
                    )
                )
            for i in model_setting["output"]:
                output_data.append(
                    pystache.render(
                        PredictConfigOutputParam, {"data_type": i["data_type"], "dims": i["dims"], "name": i["name"]}
                    )
                )

            config_data = PredictConfig.format(
                platform=self.platform,
                max_batch_size=model_setting.get("max_batch_size", 0),
                input_data=",".join(input_data),
                output_data=",".join(output_data),
            )
            f.write(config_data)

        # 复制labels.txt
        file_storage.copy(self.model.tag_upload_path, file_storage.join(_model_path, "labels.txt"))

        # 复制模型
        self.copy_model_to_triton_workspace(_model_version_path)
