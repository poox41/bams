from flask import Blueprint

from app.model_repo.schema import (
    ModelCompressVersionSchema,
    ModelFileSearchSchema,
    ModelNetSchema,
    ModelRepoSchema,
    ModelRepoVersionSchema,
    PredictServerSchema,
)

from app.model_repo.view import (
    cancel_predict_server_view,
    create_model_compress_version_view,
    create_model_record_view,
    create_model_version_view,
    create_predict_server_view,
    delete_model_compress_version_view,
    delete_model_repo_view,
    delete_model_version_view,
    delete_predict_server_view,
    download_model_json_file_view,
    get_compress_monitor_view,
    get_compress_result_download_view,
    get_model_compress_version_detail_view,
    get_model_compress_version_pods_view,
    get_model_repo_version_view,
    get_model_repo_view,
    get_pod_container_log_view,
    get_predict_server_depends_v2_view,
    get_predict_server_depends_view,
    get_predict_server_log_view,
    get_predict_server_status_view,
    list_all_model_repo_version_view,
    list_all_model_repo_view,
    list_model_compress_version_all_view,
    list_model_compress_version_view,
    list_model_repo_v2_view,
    list_model_repo_version_v2_view,
    list_model_repo_version_view,
    list_model_repo_view,
    list_support_model_net_view,
    put_model_compress_version_status_view,
    restart_predict_server_view,
    reupload_model_version_file_view,
    search_model_file_view,
    stop_predict_server_view,
    update_model_record_version_view,
    update_model_record_view,
    stat_model_repo_version_view,
    stat_model_repo_day_version_view,
)
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema, customize_paginate_schema
from app.utils.validator import ViewFuncWarpper

model_repo_management = Blueprint("model_repo_management", __name__)

model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo",
    view_func=ViewFuncWarpper(
        list_model_repo_view,
        description=u"列出模型仓库记录-分页",
        responses={
            "200": {
                "schema": customize_paginate_schema(ModelRepoSchema),
                "opts": {"many": True},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/all",
    view_func=ViewFuncWarpper(
        list_all_model_repo_view,
        description=u"列出模型仓库记录-不分页",
        responses={
            "200": {
                "schema": ModelRepoSchema,
                "opts": {"many": True},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo",
    view_func=ViewFuncWarpper(
        create_model_record_view,
        description="创建模型",
        body=ModelRepoSchema,
        body_opts={"exclude": ["created_at", "updated_at", "id"]},
        responses={"200": {"description": u"创建成功"}},
        audit_log=True,
        tags=[
            "model_repo",
        ],
    ),
    methods=["POST"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<repo_id>",
    view_func=ViewFuncWarpper(
        update_model_record_view,
        description="修改模型信息",
        body=ModelRepoSchema,
        body_opts={"only": ["model_name", "desc"]},
        responses={"200": {"description": u"修改成功"}},
        audit_log=True,
        tags=[
            "model_repo",
        ],
    ),
    methods=["PUT"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>",
    view_func=ViewFuncWarpper(
        get_model_repo_view,
        description=u"获取模型仓库记录详情",
        responses={
            "200": {"schema": ModelRepoSchema, "description": u"获取成功", "opts": {"exclude": ("space", "user")}},
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>",
    view_func=ViewFuncWarpper(
        get_model_repo_version_view,
        description=u"获取模型版本详情",
        responses={
            "200": {"schema": ModelRepoVersionSchema, "description": u"获取成功", "opts": {"exclude": ("space", "user")}},
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/model_net",
    view_func=ViewFuncWarpper(
        list_support_model_net_view,
        description=u"获取模型仓网络所有支持网络",
        responses={"200": {"schema": ModelNetSchema, "description": u"创建成功"}},
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>",
    view_func=ViewFuncWarpper(
        update_model_record_version_view,
        description=u"修改模型版本信息",
        body=ModelRepoVersionSchema,
        body_opts={"only": ["model_name", "desc"]},
        responses={"200": {"description": u"创建成功"}},
        audit_log=True,
        tags=[
            "model_repo",
        ],
    ),
    methods=["PUT"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version",
    view_func=ViewFuncWarpper(
        create_model_version_view,
        description="创建模型版本",
        responses={"200": {"description": u"创建成功"}},
        audit_log=True,
        tags=[
            "model_repo",
        ],
    ),
    methods=["POST"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version",
    view_func=ViewFuncWarpper(
        list_model_repo_version_view,
        description=u"获取模型仓库记录版本",
        responses={
            "200": {
                "schema": paginate_schema(ModelRepoVersionSchema),
                "description": u"获取成功",
                "opts": {"many": True},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/all",
    view_func=ViewFuncWarpper(
        list_all_model_repo_version_view,
        description=u"获取所有模型仓库记录版本",
        responses={
            "200": {
                "schema": ModelRepoVersionSchema,
                "description": u"获取成功",
                "opts": {"many": True},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>",
    view_func=ViewFuncWarpper(
        delete_model_repo_view,
        description="删除模型仓库记录",
        responses={"200": {"description": u"获取成功"}},
        audit_log=True,
        tags=[
            "model_repo",
        ],
    ),
    methods=["DELETE"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version>",
    view_func=ViewFuncWarpper(
        delete_model_version_view,
        description=u"删除模型仓库模型版本",
        responses={"200": {"description": u"获取成功"}},
        audit_log=True,
        tags=[
            "model_repo",
        ],
    ),
    methods=["DELETE"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/search_file",
    view_func=ViewFuncWarpper(
        search_model_file_view,
        description=u"通用文件搜索功能",
        responses={
            "200": {
                "schema": ModelFileSearchSchema,
                "description": u"获取成功",
                "opts": {"exclude": ("space", "user")},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)

model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/reupload",
    view_func=ViewFuncWarpper(
        reupload_model_version_file_view,
        description=u"重新上传文件",
        responses={"200": {"description": "上传成功"}},
        tags=[
            "model_repo",
        ],
    ),
    methods=["POST"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/v2",
    view_func=ViewFuncWarpper(
        list_model_repo_v2_view,
        description=u"列出模型仓库记录-其他模块调用",
        responses={
            "200": {
                "schema": paginate_schema(ModelRepoSchema),
                "opts": {
                    "many": True,
                    "only": (
                        "id",
                        "model_name",
                        "model_type",
                        "version_count",
                        "created_at",
                        "username",
                        "desc",
                    ),
                },
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/v2",
    view_func=ViewFuncWarpper(
        list_model_repo_version_v2_view,
        description=u"获取所有模型仓库记录版本-其他模块调用",
        responses={
            "200": {
                "schema": paginate_schema(ModelRepoVersionSchema),
                "description": u"获取成功",
                "opts": {
                    "many": True,
                    "only": (
                        "id",
                        "model_repo_id",
                        "model_version",
                        "ai_framework_type",
                        "model_net",
                        "model_file_type",
                        "model_precision",
                        "model_accuracy",
                        "desc",
                    ),
                },
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/model.json",
    view_func=ViewFuncWarpper(
        download_model_json_file_view,
        description=u"离线sdk配置文件下载",
        header=None,
        responses={
            "200": {
                "description": u"获取成功",
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


# 模型推理接口
model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/predict",
    view_func=ViewFuncWarpper(
        create_predict_server_view,
        description=u"创建模型推理服务",
        responses={
            "201": {
                "schema": PredictServerSchema,
                "description": "创建成功",
                "opts": {"exclude": ("space", "user")},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["POST"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/predict/<server_id>",
    view_func=ViewFuncWarpper(
        get_predict_server_status_view,
        description=u"模型推理服务详情",
        responses={
            "200": {
                "schema": PredictServerSchema,
                "description": u"获取成功",
                "opts": {"exclude": ("space", "user")},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/predict/<server_id>/cancel",
    view_func=ViewFuncWarpper(
        cancel_predict_server_view,
        description=u"取消模型推理服务排队",
        responses={"200": {"description": "取消成功"}},
        tags=[
            "model_repo",
        ],
    ),
    methods=["PUT"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/predict/<server_id>/stop",
    view_func=ViewFuncWarpper(
        stop_predict_server_view,
        description=u"终止模型推理服务",
        responses={"200": {"description": "终止成功"}},
        tags=[
            "model_repo",
        ],
    ),
    methods=["PUT"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/predict/<server_id>/restart",
    view_func=ViewFuncWarpper(
        restart_predict_server_view,
        description=u"重启模型推理服务",
        responses={"200": {"description": "重启成功"}},
        tags=[
            "model_repo",
        ],
    ),
    methods=["PUT"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/predict/<server_id>",
    view_func=ViewFuncWarpper(
        delete_predict_server_view,
        description=u"删除模型推理服务",
        responses={"200": {"description": "删除成功"}},
        tags=[
            "model_repo",
        ],
    ),
    methods=["DELETE"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/predict_server/<server_id>/depends",
    view_func=ViewFuncWarpper(
        get_predict_server_depends_view,
        description=u"获取推理服务依赖",
        responses={
            "200": {
                "description": u"获取成功",
                "opts": {"exclude": ("space", "user")},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)

model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/predict_server/<server_id>/depends/v2",
    view_func=ViewFuncWarpper(
        get_predict_server_depends_v2_view,
        description=u"获取推理服务依赖v2",
        responses={
            "200": {
                "description": u"获取成功",
                "opts": {"exclude": ("space", "user")},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)

model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/version/<version_id>/predict/<server_id>/log",
    view_func=ViewFuncWarpper(
        get_predict_server_log_view,
        description=u"获取推理服务日志",
        responses={"200": {"description": u"获取成功"}},
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


# 模型压缩接口
model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version",
    view_func=ViewFuncWarpper(
        list_model_compress_version_view,
        description=u"列出模型仓库记录的压缩版本-分页",
        responses={"200": {"schema": paginate_schema(ModelCompressVersionSchema)}},
        tags=["model_repo", "compress"],
    ),
    methods=["GET"],
)

model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version/all",
    view_func=ViewFuncWarpper(
        list_model_compress_version_all_view,
        description=u"列出模型仓库记录的压缩版本",
        responses={"200": {"schema": ModelCompressVersionSchema, "opts": {"many": True}}},
        tags=["model_repo", "compress"],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version",
    view_func=ViewFuncWarpper(
        create_model_compress_version_view,
        description=u"创建模型仓库记录的压缩版本",
        body=ModelCompressVersionSchema,
        body_opts={"exclude": ["id", "created_at", "updated_at", "model_repo_id"]},
        responses={"201": {"description": u"创建成功"}},
        tags=["model_repo", "compress"],
    ),
    methods=["POST"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version/<version>",
    view_func=ViewFuncWarpper(
        get_model_compress_version_detail_view,
        description=u"模型仓库记录的压缩版本详情",
        responses={"200": {"schema": ModelCompressVersionSchema}},
        tags=["model_repo", "compress"],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version/<version>",
    view_func=ViewFuncWarpper(
        delete_model_compress_version_view,
        description=u"删除压缩版本",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
    ),
    methods=["DELETE"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version/<version>",
    view_func=ViewFuncWarpper(
        put_model_compress_version_status_view,
        description=u"修改压缩版本任务的状态",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
    ),
    methods=["PUT"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version/<version>/pods",
    view_func=ViewFuncWarpper(
        get_model_compress_version_pods_view,
        description=u"获取压缩任务的pod列表",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/pod/<pod_name>/container/<container_name>",
    view_func=ViewFuncWarpper(
        get_pod_container_log_view,
        description=u"获取pod对应容器日志",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version/<version>/monitor",
    view_func=ViewFuncWarpper(
        get_compress_monitor_view,
        description=u"获取模型压缩任务监控",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
    ),
    methods=["GET"],
)

model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/<model_repo_id>/compress/version/<version>/result_path",
    view_func=ViewFuncWarpper(
        get_compress_result_download_view,
        description=u"获取压缩任务下的文件列表",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
    ),
    methods=["GET"],
)

model_repo_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_repo/version/stat",
    view_func=ViewFuncWarpper(
        stat_model_repo_version_view,
        description=u"统计模型仓库记录版本数量",
        responses={
            "200": {
                "description": u"获取成功",
                "opts": {"many": True},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)


model_repo_management.add_url_rule(
    rule="/v1/model_repo/day",
    view_func=ViewFuncWarpper(
        stat_model_repo_day_version_view,
        description=u"统计某天新增模型仓库记录版本数量",
        responses={
            "200": {
                "description": u"获取成功",
                "opts": {"many": True},
            }
        },
        tags=[
            "model_repo",
        ],
    ),
    methods=["GET"],
)
