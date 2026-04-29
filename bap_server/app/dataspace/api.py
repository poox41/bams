from flask import Blueprint
from marshmallow import Schema, fields

from app.dataspace.schema import DataWorkSpaceSchema, FileDetail, ToolSchema, FilePath, FileName, FileListSchema
from app.dataspace.view import (
    create_data_workspace_view,
    delete_data_workspace_view,
    get_data_workspace_file_detail_view,
    get_data_workspace_view,
    list_data_workspace_file_view,
    list_data_workspace_view,
    save_enhancement_view,
    get_tool_view,
    list_tool_file_view,
    file_list_view,
    multi_delete_data_workspace_file_view, reset_data_workspace_file_view, api_picture_redirect,
)
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

dataspace_management = Blueprint("dataspace_management", __name__)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace",
    view_func=ViewFuncWarpper(
        list_data_workspace_view,
        description=u"获取数据工作区列表",
        query=DataWorkSpaceSchema,
        query_opts={"only": ("name")},
        responses={"200": {"schema": paginate_schema(DataWorkSpaceSchema)},},
        tags=["dataspace",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "workspace.query"},
    ),
    methods=["GET"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace",
    view_func=ViewFuncWarpper(
        create_data_workspace_view,
        description=u"新增数据工作区",
        body=DataWorkSpaceSchema,
        body_opts={"only": ("source_path", "desc", "name")},
        responses={"200": {"description": u"新增成功"},},
        tags=["dataspace",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "workspace.manage"},
    ),
    methods=["POST"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>",
    view_func=ViewFuncWarpper(
        get_data_workspace_view,
        description=u"数据工作区详情",
        responses={"200": {"schema": DataWorkSpaceSchema},},
        tags=["dataspace",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>/files",
    view_func=ViewFuncWarpper(
        list_data_workspace_file_view,
        description=u"数据工作区图片列表",
        query=FileDetail,
        query_opts={"only": ("file_type", "file_name")},
        responses={"200": {"schema": paginate_schema(FilePath)},},
        tags=["dataspace",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)
# 新建控制台api方式转发url地址
dataspace_management.add_url_rule(
    rule="/v1/spaces/api/forwarding",
    view_func=ViewFuncWarpper(
        api_picture_redirect,
        description=u"url地址转发",
        query=FileDetail,
        query_opts={"only": ("redirect",)},
        responses={"200": {
            "schema": type("ApiDataSchema", (Schema,),
                           {"http_status": fields.Integer(), "result": fields.Dict()})}, },
        tags=["dataspace", ],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>",
    view_func=ViewFuncWarpper(
        delete_data_workspace_view,
        description=u"删除数据工作区",
        responses={"200": {"description": "删除成功"},},
        tags=["dataspace",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "workspace.manage"},
    ),
    methods=["DELETE"],
)


dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>/file/<file_name>",
    view_func=ViewFuncWarpper(
        get_data_workspace_file_detail_view,
        description=u"获取工作区文件详情",
        responses={"200": {"schema": FilePath},},
        tags=["dataspace",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>/<file_name>/save",
    view_func=ViewFuncWarpper(
        save_enhancement_view, description=u"图像增强保存", responses={"200": {"description": "保存成功"},}, tags=["dataspace",],
    ),
    methods=["POST"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>/toolbar/<task_type>",
    view_func=ViewFuncWarpper(
        get_tool_view,
        description=u"获取工具栏",
        responses={"200": {"schema": ToolSchema, "opts": {"many": True}},},
        tags=["dataspace",],
    ),
    methods=["GET"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>/tool_files/<file_type>",
    view_func=ViewFuncWarpper(
        list_tool_file_view,
        description=u"数据工作台图片列表",
        responses={"200": {"schema": FileName},},
        tags=["dataspace",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>/file_list",
    view_func=ViewFuncWarpper(
        file_list_view,
        description=u"数据工作台图片列表",
        query=FileDetail,
        query_opts={"only": ("file_type")},
        responses={"200": {"schema": FilePath},},
        tags=["dataspace",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>/multi_delete",
    view_func=ViewFuncWarpper(
        multi_delete_data_workspace_file_view,
        description=u"批量删除工作区内的文件",
        body=FileListSchema,
        body_opts={"only": ("file_list",)},
        responses={"200": {"description": u"删除成功"},},
        tags=["dataspace",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "workspace.manage"},
    ),
    methods=["POST"],
)

dataspace_management.add_url_rule(
    rule="/v1/spaces/<space_id>/dataspace/<dataspace_id>/reset",
    view_func=ViewFuncWarpper(
        reset_data_workspace_file_view,
        description=u"复位图片",
        body=FileListSchema,
        body_opts={"only": ("file_list",)},
        responses={"200": {"description": u"复位成功"},},
        tags=["dataspace",],
        audit_log=True,
        # check_perm={"router_name": "DataWorkSpaceList", "access_code": "workspace.manage"},
    ),
    methods=["PATCH"],
)
