from flask import Blueprint

from app.utils.validator import ViewFuncWarpper
from app.blob.view import (
    download_file_view,
    download_upload_file_view,
    file_upload_stream_view,
    get_dap_developer_doc_view,
    get_dir_tree_view,
    get_static_file_view,
)

blob_management = Blueprint("blob_management", __name__)


blob_management.add_url_rule(
    rule="/v1/developer-standard.html",
    view_func=ViewFuncWarpper(
        get_dap_developer_doc_view,
        header=None,
        description=u"获取文件",
        responses={"200": {"description": u"成功"}},
        tags=["blob"],
    ),
    methods=["GET"],
)


blob_management.add_url_rule(
    rule="/v1/blobs/static/<second_dir>/<file_name>",
    endpoint="return static",
    view_func=ViewFuncWarpper(
        get_static_file_view,
        header=None,
        description=u"返回静态文件",
        responses={"200": {"description": u"成功"}},
        tags=["blob"],
    ),
    methods=["GET"],
)

blob_management.add_url_rule(
    rule="/v1/spaces/<space_id>/blobs/dir",
    view_func=ViewFuncWarpper(
        get_dir_tree_view, description=u"获取文件", responses={"200": {"description": u"成功"}}, tags=["blob"]
    ),
    methods=["GET"],
)


blob_management.add_url_rule(
    rule="/v1/blobs/stream/upload",
    view_func=ViewFuncWarpper(
        file_upload_stream_view,
        header=None,
        description=u"用户流式上传文件",
        responses={"200": {"description": u"上传成功"}},
        tags=["storage"],
    ),
    methods=["POST"],
)

blob_management.add_url_rule(
    rule="/v1/blobs/files/<upload_id>",
    view_func=ViewFuncWarpper(
        download_upload_file_view,
        header=None,
        description=u"获取文件",
        responses={"200": {"description": u"成功"}},
        tags=["blob"],
    ),
    methods=["GET"],
)

blob_management.add_url_rule(
    rule="/v1/spaces/<space_id>/blobs/files/<path:dummy>",
    view_func=ViewFuncWarpper(
        download_file_view,
        header=None,
        description=u"获取文件",
        responses={"200": {"description": u"成功"}},
        tags=["blob"],
    ),
    methods=["GET"],
)
