from flask import Blueprint
from app.utils.validator import ViewFuncWarpper
from app.micro.schema import MicroSchema, MicroSearchSchema
from app.micro.view import list_micro_view

micro_management = Blueprint("micro_management", __name__)

micro_management.add_url_rule(
    rule="/v1/micro",
    endpoint="list_micro",
    view_func=ViewFuncWarpper(
        list_micro_view,
        header=None,
        description=u"列出所有的微服务",
        query=MicroSearchSchema,
        responses={"200": {"schema": MicroSchema, "opts": {"many": True}}},
        tags=["micro"],
    ),
    methods=["GET"],
)
