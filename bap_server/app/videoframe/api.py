from flask import Blueprint

from app.dataspace.schema import FilePath
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper
from app.videoframe.schema import VideoframeTaskSchema
from app.videoframe.view import (
    get_videoframe_task_view,
    create_videoframe_task_view,
    get_videoframe_file_list_view,
    videoframe_task_job_action_view,
    migrate_videoframe2dataspace_view,
    delete_videoframe_task_view,
)

videoframe_management = Blueprint("videoframe_management", __name__)


videoframe_management.add_url_rule(
    rule="/v1/spaces/<space_id>/videoframe/task",
    view_func=ViewFuncWarpper(
        create_videoframe_task_view,
        body=VideoframeTaskSchema,
        body_opts={
            "only": (
                "data_workspace_id",
                "vedio_name",
                "videoframe_type",
                "videoframe_parameters",
                "container_resource_json",
                "total"
            )
        },
        description=u"创建视频抽帧任务",
        responses={"201": {"schema": VideoframeTaskSchema, "opts": {"exclude": ("space", "user")}}},
        tags=["videoframe",],
        audit_log=True,
    ),
    methods=["POST"],
)

videoframe_management.add_url_rule(
    rule="/v1/spaces/<space_id>/videoframe/task",
    view_func=ViewFuncWarpper(
        get_videoframe_task_view,
        description=u"获取视频抽帧任务状态",
        query=VideoframeTaskSchema,
        query_opts={"only": ("data_workspace_id")},
        responses={
            "200": {
                "schema": VideoframeTaskSchema,
                "description": u"获取成功",
                "opts": {"exclude": ("space", "user", "job_config")},
            },
            "404": {"schema": APIException, "description": u"找不到对应的视频抽帧信息"},
        },
        tags=["videoframe",],
    ),
    methods=["GET"],
)

videoframe_management.add_url_rule(
    rule="/v1/spaces/<space_id>/videoframe/task/<videoframe_task_id>/file_list",
    view_func=ViewFuncWarpper(
        get_videoframe_file_list_view,
        description=u"获取视频抽帧后的图片",
        responses={
            "200": {
                "schema": paginate_schema(FilePath),
                "description": u"获取成功",
                "opts": {"exclude": ("space", "user", "job_config")},
            },
            "404": {"schema": APIException, "description": u"找不到抽帧后的图片信息"},
        },
        tags=["videoframe",],
    ),
    methods=["GET"],
)

videoframe_management.add_url_rule(
    rule="/v1/spaces/<space_id>/videoframe/task/<videoframe_task_id>",
    view_func=ViewFuncWarpper(
        videoframe_task_job_action_view,
        description="更新抽帧job状态",
        responses={"200": {"schema": VideoframeTaskSchema, "description": u"配置成功"}},
        audit_log=True,
        tags=["videoframe",],
    ),
    methods=["PATCH"],
)

videoframe_management.add_url_rule(
    rule="/v1/spaces/<space_id>/videoframe/task/<videoframe_task_id>/dataspace",
    view_func=ViewFuncWarpper(
        migrate_videoframe2dataspace_view,
        description=u"迁移增强强后的图片",
        body=VideoframeTaskSchema,
        body_opts={"only": ("data_workspace_id",)},
        responses={
            "200": {
                "schema": VideoframeTaskSchema,
                "description": u"迁移成功",
                "opts": {"exclude": ("space", "user", "job_config")},
            },
            "404": {"schema": APIException, "description": u"迁移失败"},
        },
        audit_log=True,
        tags=["videoframe",],
    ),
    methods=["POST"],
)

videoframe_management.add_url_rule(
    rule="/v1/spaces/<space_id>/videoframe/task/<videoframe_task_id>",
    view_func=ViewFuncWarpper(
        delete_videoframe_task_view,
        description=u"删除增强任务",
        responses={"200": {"description": u"删除成功",}},
        audit_log=True,
        tags=["videoframe",],
    ),
    methods=["DELETE"],
)
