from flask import Blueprint

from app.datasets.schema import DataSetSchema, DataSetListSchema
from app.utils.api_exception import APIException
from app.utils.validator import ViewFuncWarpper
from .view import (
    list_datasets_view,
    create_dataset_view,
    get_dataset_view,
    delete_dataset_view,
    list_datasets_version_view,
    delete_dataset_version_view,
    download_dataset_file_view, list_all_datasets_view, list_all_datasets_version_view,
)
from ..utils.common import paginate_schema

dataset_management = Blueprint("dataset_management", __name__)

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets",
    view_func=ViewFuncWarpper(
        list_datasets_view,
        description=u"列出数据集信息",
        query=DataSetSchema,
        query_opts={"only": ("name", "search_mode")},
        responses={
            "200": {"schema": paginate_schema(DataSetListSchema), "opts": {"many": True}, "description": u"数据集信息"},
            "404": {"schema": APIException, "description": u"找不到对应的数据集信息"},
        },
        tags=["dataset",],
        check_perm={"router_name": "DatasetList", "access_code": "dataset.query"},
    ),
    methods=["GET"],
)

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets/list",
    view_func=ViewFuncWarpper(
        list_all_datasets_view,
        description=u"列出所有数据集",
        responses={
            "200": {"schema": DataSetListSchema, "opts": {"many": True}, "description": u"数据集信息"},
            "404": {"schema": APIException, "description": u"找不到对应的数据集信息"},
        },
        tags=["dataset",],
    ),
    methods=["GET"],
)

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets/version/list",
    view_func=ViewFuncWarpper(
        list_all_datasets_version_view,
        description=u"列出数据集所有版本",
        query=DataSetSchema,
        query_opts={"only": ("name",)},
        responses={
            "200": {"schema": DataSetListSchema, "opts": {"many": True}, "description": u"数据集信息"},
            "404": {"schema": APIException, "description": u"找不到对应的数据集信息"},
        },
        tags=["dataset",],
    ),
    methods=["GET"],
)

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets/version",
    view_func=ViewFuncWarpper(
        list_datasets_version_view,
        description=u"数据集版本信息",
        query=DataSetSchema,
        query_opts={"only": ("name", "version", "search_mode")},
        responses={
            "200": {"schema": paginate_schema(DataSetSchema), "opts": {"many": True}, "description": u"数据集信息"},
            "404": {"schema": APIException, "description": u"找不到对应的数据集信息"},
        },
        tags=["dataset",],
        check_perm={"router_name": "DatasetList", "access_code": "dataset.query"},
    ),
    methods=["GET"],
)

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets",
    view_func=ViewFuncWarpper(
        create_dataset_view,
        description="创建数据集&数据集版本",
        body=DataSetSchema,
        body_opts={
            "only": (
                "name",
                "version",
                "description",
                "data_type",
                "annotation_type",
                "dataset_type",
                "label_format",
                "import_method",
                "dataset_file_path",
            )
        },
        responses={
            "201": {"schema": DataSetSchema, "description": u"添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["dataset",],
        audit_log=True,
        check_perm={"router_name": "DatasetList", "access_code": "dataset.manage"},
    ),
    methods=["POST"],
)

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets/<dataset_id>",
    view_func=ViewFuncWarpper(
        get_dataset_view,
        description=u"查询单个数据集信息",
        responses={
            "200": {"schema": DataSetSchema, "description": u"数据集信息"},
            "404": {"schema": APIException, "description": u"找不到对应的数据集信息"},
        },
        tags=["dataset",],
        check_perm={"router_name": "DatasetList", "access_code": "dataset.query"},
    ),
    methods=["GET"],
)

# dataset_management.add_url_rule(
#     rule="/v1/spaces/<space_id>/datasets/<dataset_id>",
#     view_func=ViewFuncWarpper(
#         update_dataset_view,
#         description="更新数据集",
#         body=DataSetSchema,
#         body_opts={"only": ("name", "description", "data_type", "import_method", "file_path", "star")},
#         responses={
#             "200": {"schema": DataSetSchema, "description": u"修改成功"},
#             "400": {"schema": APIException, "description": "请求内容无效"},
#             "409": {"schema": APIException, "description": "存在冲突"},
#         },
#         tags=["dataset", ]
#     ),
#     methods=["PATCH"]
# )

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets/<dataset_id>",
    view_func=ViewFuncWarpper(
        delete_dataset_version_view,
        description=u"删除数据集版本",
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "数据集不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["dataset",],
        audit_log=True,
        check_perm={"router_name": "DatasetList", "access_code": "dataset.manage"},
    ),
    methods=["DELETE"],
)

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets",
    view_func=ViewFuncWarpper(
        delete_dataset_view,
        description=u"删除数据集",
        query=DataSetSchema,
        query_opts={"only": ("name",)},
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "数据集不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["dataset",],
        audit_log=True,
        check_perm={"router_name": "DatasetList", "access_code": "dataset.manage"},
    ),
    methods=["DELETE"],
)

dataset_management.add_url_rule(
    rule="/v1/spaces/<space_id>/datasets/download/<dataset_id>",
    view_func=ViewFuncWarpper(
        download_dataset_file_view,
        description=u"下载数据集",
        responses={
            "200": {"description": u"获取成功"},
            "404": {"schema": APIException, "description": "数据不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["dataset",],
        check_perm={"router_name": "DatasetList", "access_code": "dataset.query"},
    ),
    methods=["GET"],
)
