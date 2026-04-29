from flask import Blueprint

from app.filemanager.schema import FileManagerSchema
from app.filemanager.view import file_manager_upgrade_view, get_file_manager_view, tif2jpg_view
from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper

file_manager_management = Blueprint("file_manager_management", __name__)

file_manager_management.add_url_rule(
    rule="/v1/spaces/<space_id>/file_manager",
    view_func=ViewFuncWarpper(
        get_file_manager_view,
        description=u"查询file-manager信息",
        responses={
            "200": {
                "schema": FileManagerSchema,
                "description": u"file_manager信息,状态status包括:creating,running,stop,insufficient,fail",
            },
            "404": {"schema": APIException, "description": u"找不到对应的服务信息"},
        },
        tags=["file_manager"],
    ),
    methods=["GET"],
)

file_manager_management.add_url_rule(
    rule="/v1/spaces/<space_id>/tif2jpg",
    view_func=ViewFuncWarpper(
        tif2jpg_view, description=u"tif图片转jpg", responses={"200": {"description": u"ddd"}}, tags=["file_manager"]
    ),
    methods=["POST"],
)


file_manager_management.add_url_rule(
    rule="/v1/spaces/<space_id>/upgrade/v2",
    view_func=ViewFuncWarpper(
        file_manager_upgrade_view,
        header=None,
        description=u"文件管理升级",
        responses={"200": {"description": u"ddd"}},
        tags=["file_manager"],
    ),
    methods=["GET"],
)
