from flask import Blueprint

from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper
from app.model_images.schema import ModelImagesSchema
from app.model_images.view import (
    list_model_images_view,
    create_model_images_view,
    create_model_images_workspace_view,
    get_model_images_detail_view,
    cancel_model_images_view,
    stop_model_images_view,
    get_model_images_version_pods_view,
    get_model_images_pod_container_log_view,
    delete_model_image_view, check_registry_view, check_modelimage_name_view,
)

model_images_management = Blueprint("model_images_management", __name__)


model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/task",
    view_func=ViewFuncWarpper(
        create_model_images_view,
        description=u"创建模型镜像任务",
        body=ModelImagesSchema,
        body_opts={
            "only": (
                "name",
                "model_repo_id",
                "model_version_id",
                "registry_url",
                "registry_username",
                "registry_password",
                "image_name",
                "image_version",
                "predict_framework",
                "description",
            )
        },
        responses={
            "201": {"schema": ModelImagesSchema, "description": "创建成功", "opts": {"exclude": ("registry_password",)},}
        },
        audit_log=True,
        tags=["model_images",],
        check_perm={"router_name": "MirrorList", "access_code": "modelMirror.manage"}
    ),
    methods=["POST"],
)


model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/task/<model_image_id>/workspace",
    view_func=ViewFuncWarpper(
        create_model_images_workspace_view,
        description=u"创建镜像任务Job",
        body=ModelImagesSchema,
        body_opts={"only": ("container_resource_json",)},
        responses={
            "201": {"schema": ModelImagesSchema, "description": "创建成功", "opts": {"exclude": ("registry_password",)},}
        },
        audit_log=True,
        tags=["model_images",],
        check_perm={"router_name": "MirrorList", "access_code": "modelMirror.manage"}
    ),
    methods=["POST"],
)

model_images_management.add_url_rule(
    rule="/v1/<space_id>/registry/check",
    view_func=ViewFuncWarpper(
        check_registry_view,
        description=u"检查镜像仓权限",
        body=ModelImagesSchema,
        body_opts={"only": (
                "name",
                "registry_url",
                "registry_username",
                "registry_password",)},
        responses={
            "201": {"schema": ModelImagesSchema, "description": "检测成功", "opts": {"exclude": ("registry_password",)},}
        },
        audit_log=True,
        tags=["model_images",],
    ),
    methods=["POST"],
)

model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/task/check_name",
    view_func=ViewFuncWarpper(
        check_modelimage_name_view,
        description=u"检查任务名存在",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_images"],
        check_perm={"router_name": "MirrorList", "access_code": "modelMirror.query"}
    ),
    methods=["GET"],
)

model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/task/list",
    view_func=ViewFuncWarpper(
        list_model_images_view,
        description=u"列出模型镜像任务信息",
        responses={"200": {"schema": paginate_schema(ModelImagesSchema), "opts": {"many": True, "exclude": ("registry_password",)}}},
        tags=["model_images"],
        check_perm={"router_name": "MirrorList", "access_code": "modelMirror.query"}
    ),
    methods=["GET"],
)

model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/task/<model_image_id>/detail",
    view_func=ViewFuncWarpper(
        get_model_images_detail_view,
        description=u"获取模型镜像任务详细信息",
        responses={"200": {"schema": ModelImagesSchema,"opts": {"exclude": ("registry_password",)}}},
        tags=["model_images"],
        check_perm={"router_name": "MirrorList", "access_code": "modelMirror.query"}
    ),
    methods=["GET"],
)


model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/<model_image_id>/cancel",
    view_func=ViewFuncWarpper(
        cancel_model_images_view,
        description=u"取消模型镜像排队",
        responses={"200": {"description": "取消成功"}},
        audit_log=True,
        tags=["model_images",],
        check_perm={"router_name": "MirrorList", "access_code": "modelMirror.query"}
    ),
    methods=["PUT"],
)
model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/<model_image_id>/stop",
    view_func=ViewFuncWarpper(
        stop_model_images_view,
        description=u"终止模型镜像任务",
        responses={"200": {"description": "终止成功"}},
        audit_log=True,
        tags=["model_images",],
        check_perm={"router_name": "MirrorList", "access_code": "modelMirror.query"}
    ),
    methods=["PUT"],
)

model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/<model_image_id>/pods",
    view_func=ViewFuncWarpper(
        get_model_images_version_pods_view,
        description=u"获取模型镜像的pod列表",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_images"],
    ),
    methods=["GET"],
)

model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/<model_image_id>/pod/<pod_name>/<container_name>/logs",
    view_func=ViewFuncWarpper(
        get_model_images_pod_container_log_view,
        description=u"获取pod对应容器日志",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_images"],
    ),
    methods=["GET"],
)


model_images_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_images/<model_image_id>/delete",
    view_func=ViewFuncWarpper(
        delete_model_image_view,
        description=u"删除模型镜像",
        responses={"200": {"description": "删除成功"}},
        audit_log=True,
        tags=["model_images",],
        check_perm={"router_name": "MirrorList", "access_code": "modelMirror.manage"}
    ),
    methods=["DELETE"],
)
