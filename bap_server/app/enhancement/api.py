from flask import Blueprint

from app.dataspace.schema import FilePath
from app.enhancement.schema import EnhancementTaskSchema
from app.enhancement.view import (
    create_enhancement_task_view,
    get_enhancement_task_view,
    get_enhancement_file_list_view,
    delete_enhancement_task_view,
    migrate_enhancement2dataspace_view, enhancement_task_job_action_view,
)
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

enhancement_management = Blueprint("enhancement_management", __name__)


enhancement_management.add_url_rule(
    rule="/v1/spaces/<space_id>/enhancement/task",
    view_func=ViewFuncWarpper(
        get_enhancement_task_view,
        description=u"获取图像增强任务",
        query=EnhancementTaskSchema,
        query_opts={"only": ("data_workspace_id")},
        responses={
            "200": {
                "schema": EnhancementTaskSchema,
                "description": u"获取成功",
                "opts": {"exclude": ("space", "user", "job_config")},
            },
            "404": {"schema": APIException, "description": u"找不到对应的图像增强信息"},
        },
        tags=["enhancement",],
    ),
    methods=["GET"],
)

enhancement_management.add_url_rule(
    rule="/v1/spaces/<space_id>/enhancement/task",
    view_func=ViewFuncWarpper(
        create_enhancement_task_view,
        body=EnhancementTaskSchema,
        body_opts={
            "only": ("data_workspace_id", "begin_index", "end_index", "enhanced_parameters", "container_resource_json")
        },
        description=u"新增增强任务",
        responses={"201": {"schema": EnhancementTaskSchema, "opts": {"exclude": ("space", "user")}}},
        tags=["enhancement",],
        audit_log=True,
    ),
    methods=["POST"],
)


enhancement_management.add_url_rule(
    rule="/v1/spaces/<space_id>/enhancement/task/<enhancement_task_id>/file_list",
    view_func=ViewFuncWarpper(
        get_enhancement_file_list_view,
        description=u"获取图像增强后的结果",
        responses={
            "200": {
                "schema": paginate_schema(FilePath),
                "description": u"获取成功",
                "opts": {"exclude": ("space", "user", "job_config")},
            },
            "404": {"schema": APIException, "description": u"找不到对应的图像增强信息"},
        },
        tags=["enhancement",],
    ),
    methods=["GET"],
)

enhancement_management.add_url_rule(
    rule="/v1/spaces/<space_id>/enhancement/task/<enhancement_task_id>",
    view_func=ViewFuncWarpper(
        delete_enhancement_task_view,
        description=u"删除增强任务",
        responses={"200": {"description": u"删除成功",}},
        audit_log=True,
        tags=["enhancement",],
    ),
    methods=["DELETE"],
)


enhancement_management.add_url_rule(
    rule="/v1/spaces/<space_id>/enhancement/task/<enhancement_task_id>/dataspace",
    view_func=ViewFuncWarpper(
        migrate_enhancement2dataspace_view,
        description=u"迁移增强强后的图片",
        body=EnhancementTaskSchema,
        body_opts={"only": ("data_workspace_id",)},
        responses={
            "200": {
                "schema": EnhancementTaskSchema,
                "description": u"迁移成功",
                "opts": {"exclude": ("space", "user", "job_config")},
            },
            "404": {"schema": APIException, "description": u"迁移失败"},
        },
        audit_log=True,
        tags=["enhancement",],
    ),
    methods=["POST"],
)


enhancement_management.add_url_rule(
    rule="/v1/spaces/<space_id>/enhancement/task/<enhancement_task_id>",
    view_func=ViewFuncWarpper(
        enhancement_task_job_action_view,
        description="更新增强job状态",
        responses={"200": {"schema": EnhancementTaskSchema, "description": u"配置成功"}},
        audit_log=True,
        tags=[
            "enhancement",
        ],
    ),
    methods=["PATCH"],
)
