from flask import Blueprint

from app.model_service.schema import ModelServiceBaseSchema, ModelServiceListSchema, ModelServiceDetailSchema
from app.model_service.view import (
    list_model_service_view,
    create_model_service_view,
    get_model_service_detail_view,
    cancel_model_service_view,
    stop_model_service_view,
    restart_model_service_view,
    delete_model_server_view,
    get_model_service_version_pods_view,
    get_model_service_pod_container_log_view, create_model_service_workspace_view,
)
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

model_service_management = Blueprint("model_service_management", __name__)


model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/task",
    view_func=ViewFuncWarpper(
        create_model_service_view,
        description=u"创建模型服务",
        body=ModelServiceBaseSchema,
        body_opts={
            "only": (
                "name",
                "model_repo_id",
                "model_version_id",
                "predict_framework",
                "description",
            )
        },
        responses={
            "201": {"schema": ModelServiceBaseSchema, "description": "创建成功", "opts": {"exclude": ("space", "user")},}
        },
        audit_log=True,
        tags=["model_service",],
        check_perm={"router_name": "ServingList", "access_code": "modelServe.manage"}
    ),
    methods=["POST"],
)

model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/task/<model_service_id>/workspace",
    view_func=ViewFuncWarpper(
        create_model_service_workspace_view,
        description=u"创建服务工作台",
        body=ModelServiceBaseSchema,
        body_opts={
            "only": (
                "container_resource_json",
            )
        },
        responses={
            "201": {"schema": ModelServiceBaseSchema, "description": "创建成功", "opts": {"exclude": ("space", "user")},}
        },
        audit_log=True,
        tags=["model_service",],
        check_perm={"router_name": "ServingList", "access_code": "modelServe.manage"}
    ),
    methods=["POST"],
)

model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/task/list",
    view_func=ViewFuncWarpper(
        list_model_service_view,
        description=u"列出模型服务信息",
        responses={"200": {"schema": paginate_schema(ModelServiceListSchema), "opts": {"many": True}}},
        tags=["model_service"],
        check_perm={"router_name": "ServingList", "access_code": "modelServe.query"}
    ),
    methods=["GET"],
)

model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/task/<model_service_id>/detail",
    view_func=ViewFuncWarpper(
        get_model_service_detail_view,
        description=u"获取模型服务详细信息",
        responses={"200": {"schema": ModelServiceDetailSchema,}},
        tags=["model_service"],
        check_perm={"router_name": "ServingList", "access_code": "modelServe.query"}
    ),
    methods=["GET"],
)

model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/<model_service_id>/cancel",
    view_func=ViewFuncWarpper(
        cancel_model_service_view,
        description=u"取消模型服务排队",
        responses={"200": {"description": "取消成功"}},
        audit_log=True,
        tags=["model_service",],
        check_perm={"router_name": "ServingList", "access_code": "modelServe.query"}
    ),
    methods=["PUT"],
)

model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/<model_service_id>/stop",
    view_func=ViewFuncWarpper(
        stop_model_service_view,
        description=u"终止模型服务",
        responses={"200": {"description": "终止成功"}},
        audit_log=True,
        tags=["model_service",],
        check_perm={"router_name": "ServingList", "access_code": "modelServe.query"}
    ),
    methods=["PUT"],
)


model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/<model_service_id>/restart",
    view_func=ViewFuncWarpper(
        restart_model_service_view,
        description=u"重启模型服务",
        responses={"200": {"description": "重启成功"}},
        audit_log=True,
        tags=["model_service",],
        check_perm={"router_name": "ServingList", "access_code": "modelServe.query"}
    ),
    methods=["PUT"],
)

model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/<model_service_id>/pods",
    view_func=ViewFuncWarpper(
        get_model_service_version_pods_view,
        description=u"获取模型服务的pod列表",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_service"],
    ),
    methods=["GET"],
)

model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/<model_service_id>/pod/<pod_name>/<container_name>/logs",
    view_func=ViewFuncWarpper(
        get_model_service_pod_container_log_view,
        description=u"获取pod对应容器日志",
        responses={"200": {"description": u"获取成功"}},
        tags=["model_service"],
    ),
    methods=["GET"],
)

model_service_management.add_url_rule(
    rule="/v1/spaces/<space_id>/model_service/<model_service_id>/delete",
    view_func=ViewFuncWarpper(
        delete_model_server_view,
        description=u"删除模型服务",
        responses={"200": {"description": "删除成功"}},
        audit_log=True,
        tags=["model_service",],
        check_perm={"router_name": "ServingList", "access_code": "modelServe.manage"}
    ),
    methods=["DELETE"],
)
