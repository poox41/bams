from flask import Blueprint

from app.common.schema import GpuTypeSchema
from app.common.view import list_gpu_type_view
from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper

common_management = Blueprint("common_management", __name__)

common_management.add_url_rule(
    rule="/v1/spaces/<space_id>/common/gpu_type",
    view_func=ViewFuncWarpper(
        list_gpu_type_view,
        description="gpu种类列表",
        responses={
            "200": {"schema": GpuTypeSchema, "description": u"添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["common", ]
    ),
    methods=["GET"]
)
