#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/17 11:15
"""
from flask import Blueprint

from app.algorithm_development.schema import WorkBenchSchema
from app.model_compress.schema import ModelCompressVersionSchema, ModelCompressProjectSchema
from app.model_compress.view import (
    list_model_compress_version_view,
    list_model_compress_version_all_view,
    create_model_compress_version_view,
    get_model_compress_version_detail_view,
    delete_model_compress_version_view,
    get_model_compress_version_pods_view,
    get_pod_container_log_view,
    get_compress_result_download_view,
    create_model_compress_project_view,
    create_model_compress_workbench_view,
    list_model_compress_view,
    get_compress_workbench_view,
    model_compress_workbench_action_view,
    delete_model_compress_workbench_view,
    get_workbench_view,
    get_edit_compress_result_view,
    model_archived_model_repository_view,
    get_model_compress_detail_view,
    stop_compress_view,
    cancel_waiting_compress_view,
    delete_compress_project_view,
)
from app.model_repo.schema import ModelRepoVersionSchema
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

model_compress_management = Blueprint("model_compress_management", __name__)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress",
    view_func=ViewFuncWarpper(
        list_model_compress_view,
        description=u"列出模型压缩项目-分页",
        responses={"200": {"schema": paginate_schema(ModelCompressProjectSchema)}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"},
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version",
    view_func=ViewFuncWarpper(
        list_model_compress_version_view,
        description=u"列出模型压缩项目的压缩版本-分页",
        query=ModelCompressVersionSchema,
        query_opts={"only": "compress_version"},
        responses={"200": {"schema": paginate_schema(ModelCompressVersionSchema)}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"},
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version/all",
    view_func=ViewFuncWarpper(
        list_model_compress_version_all_view,
        description=u"列出所有模型的压缩版本",
        query=ModelCompressVersionSchema,
        query_opts={"only": ["status"]},
        responses={"200": {"schema": ModelCompressVersionSchema, "opts": {"many": True}}},
        tags=["model_repo", "compress"],
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/detail",
    view_func=ViewFuncWarpper(
        get_model_compress_detail_view,
        description=u"模型压缩项目详情",
        responses={"200": {"schema": ModelCompressProjectSchema}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"},
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress",
    view_func=ViewFuncWarpper(
        create_model_compress_project_view,
        description=u"创建模型压缩项目",
        body=ModelCompressProjectSchema,
        body_opts={"exclude": ["id", "created_at", "updated_at", "framework_type", "template_type", "dataset_name"]},
        responses={"201": {"schema": ModelCompressProjectSchema, "description": u"创建成功"}},
        tags=["model_repo", "compress"],
        audit_log=True,
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"},
    ),
    methods=["POST"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/workbench",
    view_func=ViewFuncWarpper(
        create_model_compress_workbench_view,
        description="配置模型压缩工作台",
        body=WorkBenchSchema,
        body_opts={"only": ("container_resource_json",)},
        responses={"201": {"schema": WorkBenchSchema, "description": u"配置成功"}},
        tags=[
            "algorithm_development",
        ],
        audit_log=True,
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"},
    ),
    methods=["POST"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/workbench/<workbench_id>",
    view_func=ViewFuncWarpper(
        get_compress_workbench_view,
        description=u"查询单个算法工作台信息",
        responses={
            "200": {"schema": WorkBenchSchema, "description": u"算法工作台信息"},
            "404": {"schema": APIException, "description": u"找不到对应的算法工作台信息"},
        },
        tags=["algorithm"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"}
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version",
    view_func=ViewFuncWarpper(
        create_model_compress_version_view,
        description=u"创建交互模式模型压缩项目的压缩版本",
        body=ModelCompressVersionSchema,
        body_opts={"exclude": ["id", "created_at", "updated_at", "model_repo_id"]},
        responses={"201": {"description": u"创建成功"}},
        tags=["model_repo", "compress"],
        audit_log=True,
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["POST"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/workbench/<workbench_id>",
    view_func=ViewFuncWarpper(
        model_compress_workbench_action_view,
        description="更新模型压缩工作台状态",
        responses={"200": {"schema": WorkBenchSchema, "description": u"配置成功"}},
        audit_log=True,
        tags=[
            "algorithm_development",
        ],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["PATCH"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/workbench/<workbench_id>",
    view_func=ViewFuncWarpper(
        delete_model_compress_workbench_view,
        description=u"关闭模型压缩工作台",
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "模型压缩不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        audit_log=True,
        tags=[
            "algorithm_development",
        ],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["DELETE"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/workbench",
    view_func=ViewFuncWarpper(
        get_workbench_view,
        description=u"获取工作台详情",
        responses={"200": {"schema": WorkBenchSchema, "description": u"模型压缩版本列表"}},
        tags=[
            "algorithm_development",
        ],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"}
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version/<version_id>",
    view_func=ViewFuncWarpper(
        get_model_compress_version_detail_view,
        description=u"模型压缩记录的压缩版本详情",
        responses={"200": {"schema": ModelCompressVersionSchema}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"}
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version/<version_id>",
    view_func=ViewFuncWarpper(
        delete_model_compress_version_view,
        description=u"删除压缩版本",
        responses={"200": {"description": u"删除成功"}},
        tags=["model_repo", "compress"],
        audit_log=True,
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["DELETE"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version/<version_id>/pods",
    view_func=ViewFuncWarpper(
        get_model_compress_version_pods_view,
        description=u"获取压缩任务的pod列表",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"}
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<compress_id>/version/<ver_id>/<pod_name>/<container_name>/logs",
    view_func=ViewFuncWarpper(
        get_pod_container_log_view,
        description=u"获取pod对应容器日志",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"}
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version/<version_id>/result_path",
    view_func=ViewFuncWarpper(
        get_compress_result_download_view,
        description=u"获取压缩任务下的文件列表",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.query"}
    ),
    methods=["GET"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/result",
    view_func=ViewFuncWarpper(
        get_edit_compress_result_view,
        description=u"编辑模式获取压缩结果",
        body=ModelCompressVersionSchema,
        body_opts={"only": ["compress_version", "result_path"]},
        responses={"200": {"description": u"获取成功", "schema": ModelCompressVersionSchema}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["POST"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version/<version_id>/archive",
    view_func=ViewFuncWarpper(
        model_archived_model_repository_view,
        description=u"模型归档到模型仓",
        body=ModelRepoVersionSchema,
        body_opts={"only": ["model_version", "desc", "model_repo_id", "model_file_type"]},
        responses={"200": {"description": u"获取成功", "schema": ModelRepoVersionSchema}},
        tags=["model_repo", "compress"],
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["POST"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version/<version_id>/termination",
    view_func=ViewFuncWarpper(
        stop_compress_view,
        description="终止单个压缩",
        responses={
            "200": {"schema": ModelCompressVersionSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["compress"],
        audit_log=True,
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["DELETE"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>/version/<version_id>/cancel",
    view_func=ViewFuncWarpper(
        cancel_waiting_compress_view,
        description="取消排队",
        responses={
            "200": {"schema": ModelCompressVersionSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["compress"],
        audit_log=True,
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["DELETE"],
)

model_compress_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_compress/<model_compress_id>",
    view_func=ViewFuncWarpper(
        delete_compress_project_view,
        description="删除压缩项目",
        responses={
            "200": {"schema": ModelCompressVersionSchema, "description": "请求成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["compress"],
        audit_log=True,
        check_perm={"router_name": "ModelCompression", "access_code": "modelCompress.manage"}
    ),
    methods=["DELETE"],
)
