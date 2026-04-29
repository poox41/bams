# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: api.py
@Software: PyCharm
@Time    : 2022/2/10 1:36 下午
"""
from flask import Blueprint

from app.algorithm_development.schema import (
    AlgorithmDevelopSchema,
    ListAlgorithmDevelopSchema,
    WorkBenchSchema,
    AlgorithmVersionSchema,
)
from app.algorithm_development.view import (
    algorithm_development_workbench_action_view,
    create_algorithm_development_view,
    delete_algorithm_development_version_view,
    download_algorithm_development_version_view,
    get_algorithm_development_view,
    get_algorithm_workbench_view,
    get_task_project_file_view,
    get_workbench_view,
    list_algorithm_development_all_view,
    list_algorithm_development_version_all_view,
    list_algorithm_development_view,
    list_task_algorithm_project_dirs_view,
    list_task_algorithm_project_files_view,
    save_task_project_file_view,
    update_algorithm_development_view,
    delete_algorithm_development_view,
    create_algorithm_development_workbench_view,
    delete_algorithm_development_workbench_view,
    algorithm_release_view,
    list_algorithm_development_version_view,
)
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

algorithm_development_management = Blueprint("algorithm_development_management", __name__)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development",
    view_func=ViewFuncWarpper(
        create_algorithm_development_view,
        description="创建算法开发项目",
        body=AlgorithmDevelopSchema,
        body_opts={
            "only": ("name", "description", "framework_id", "project_type", "template_id", "dataset_id", "upload_id")
        },
        responses={
            "201": {"schema": AlgorithmDevelopSchema, "description": u"添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        audit_log=True,
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["POST"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development",
    view_func=ViewFuncWarpper(
        list_algorithm_development_view,
        description=u"算法开发项目列表",
        responses={
            "200": {
                "schema": paginate_schema(ListAlgorithmDevelopSchema),
                "opts": {"many": True},
                "description": u"算法开发项目列表",
            },
            "404": {"schema": APIException, "description": u"找不到对应的项目信息"},
        },
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>",
    view_func=ViewFuncWarpper(
        update_algorithm_development_view,
        description="更新算法开发项目",
        body=AlgorithmDevelopSchema,
        body_opts={"only": ("name", "description")},
        audit_log=True,
        responses={
            "200": {"schema": AlgorithmDevelopSchema, "description": u"修改成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["PATCH"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>",
    view_func=ViewFuncWarpper(
        delete_algorithm_development_view,
        description=u"删除算法开发项目",
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "算法不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        audit_log=True,
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["DELETE"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>",
    view_func=ViewFuncWarpper(
        get_algorithm_development_view,
        description=u"算法项目详情",
        responses={"200": {"schema": AlgorithmDevelopSchema, "description": u"算法项目信息"}},
        tags=["algorithm_development"],
    ),
    methods=["GET"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/workbench",
    view_func=ViewFuncWarpper(
        create_algorithm_development_workbench_view,
        description="配置算法工作台",
        body=WorkBenchSchema,
        body_opts={"only": ("container_resource_json",)},
        responses={"201": {"schema": WorkBenchSchema, "description": u"配置成功"}},
        audit_log=True,
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["POST"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/workbench/<workbench_id>",
    view_func=ViewFuncWarpper(
        get_algorithm_workbench_view,
        description=u"查询单个算法工作台信息",
        responses={
            "200": {"schema": WorkBenchSchema, "description": u"算法工作台信息"},
            "404": {"schema": APIException, "description": u"找不到对应的算法工作台信息"},
        },
        tags=["algorithm"],
    ),
    methods=["GET"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/workbench/<workbench_id>",
    view_func=ViewFuncWarpper(
        algorithm_development_workbench_action_view,
        description="更新算法工作台状态",
        responses={"200": {"schema": WorkBenchSchema, "description": u"配置成功"}},
        audit_log=True,
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["PATCH"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/workbench/<workbench_id>",
    view_func=ViewFuncWarpper(
        delete_algorithm_development_workbench_view,
        description=u"关闭算法工作台",
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "算法不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        audit_log=True,
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["DELETE"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/release",
    view_func=ViewFuncWarpper(
        algorithm_release_view,
        description=u"发布算法",
        body=AlgorithmVersionSchema,
        body_opts={"only": ("version_tag",)},
        responses={
            "200": {"schema": AlgorithmVersionSchema, "description": u"发布成功"},
            "404": {"schema": APIException, "description": u"找不到对应的算法工作台信息"},
        },
        audit_log=True,
        tags=["algorithm_development"],
    ),
    methods=["POST"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/version",
    view_func=ViewFuncWarpper(
        list_algorithm_development_version_view,
        description=u"已发布算法列表",
        responses={
            "200": {
                "schema": paginate_schema(AlgorithmVersionSchema),
                "opts": {"many": True},
                "description": u"算法版本列表",
            },
            "404": {"schema": APIException, "description": u"找不到对应的算法版本信息"},
        },
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/version/<version_id>/download",
    view_func=ViewFuncWarpper(
        download_algorithm_development_version_view,
        description=u"下载算法项目发布版本",
        responses={
            "200": {"description": u"下载成功"},
        },
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/version/<version_id>",
    view_func=ViewFuncWarpper(
        delete_algorithm_development_version_view,
        description=u"删除算法项目发布版本",
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "算法不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        audit_log=True,
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["DELETE"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/dir",
    view_func=ViewFuncWarpper(
        list_task_algorithm_project_dirs_view,
        description=u"列出任务式开发项目目录列表",
        responses={"200": {"description": u"列出任务式开发项目目录列表"}},
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/dir/<path:dummy>",
    view_func=ViewFuncWarpper(
        list_task_algorithm_project_files_view,
        description=u"列出任务式开发项目文件列表",
        responses={"200": {"description": u"列出任务式开发项目文件列表"}},
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/file/<path:dummy>",
    view_func=ViewFuncWarpper(
        get_task_project_file_view,
        description=u"获取任务式开发项目文件内容",
        responses={"200": {"description": u"获取任务式开发项目文件内容"}},
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/file/<path:dummy>",
    view_func=ViewFuncWarpper(
        save_task_project_file_view,
        description=u"保存任务式开发项目文件内容",
        responses={"200": {"description": u"保存任务式开发项目文件内容"}},
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["POST"],
)

algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/workbench/<workbench_id>",
    view_func=ViewFuncWarpper(
        get_workbench_view,
        description=u"获取工作台详情",
        responses={"200": {"schema": WorkBenchSchema, "description": u"算法版本列表"}},
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)


algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/all",
    view_func=ViewFuncWarpper(
        list_algorithm_development_all_view,
        description=u"获取算法开发项目列表-不分页",
        responses={
            "200": {
                "schema": ListAlgorithmDevelopSchema,
                "opts": {"many": True, "only": ["id", "name", "framework_name", "framework_id", "project_type"]},
                "description": u"算法开发项目列表",
            },
            "404": {"schema": APIException, "description": u"找不到对应的项目信息"},
        },
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)


algorithm_development_management.add_url_rule(
    rule="/v1/spaces/<space_id>/algorithm_development/<algorithm_id>/version/all",
    view_func=ViewFuncWarpper(
        list_algorithm_development_version_all_view,
        description=u"已发布算法列表-不分页",
        responses={
            "200": {
                "schema": AlgorithmVersionSchema,
                "opts": {"many": True, "only": ["id", "name"]},
                "description": u"算法版本列表",
            },
            "404": {"schema": APIException, "description": u"找不到对应的算法版本信息"},
        },
        tags=[
            "algorithm_development",
        ],
    ),
    methods=["GET"],
)
