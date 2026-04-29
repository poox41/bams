from flask import Blueprint

from app.annotation.view import (
    create_annotation_task_view,
    list_annotation_task_view,
    get_annotation_file_view,
    delete_annotation_task_view,
    update_annotation_task_view,
    ocr_algorithm_view,
    create_annotation_task_tags_view,
    get_annotation_pictures_tags_view,
    get_annotation_tags_list_task_view,
    publish_annotation_dataset_view,
    list_multi_annotation_view,
    list_annotation_task_simple_view,
    get_annotation_task_detail_view,
    update_annotation_task_label_view,
    delete_annotation_task_tags_view,
    get_annotation_file_list_view,
    get_annotation_file_detail_view,
    save_file_annotation_view,
    synchronize_dataspace_annotation_view,
    list_label_group_view, list_annotation_datasets_view,
)
from app.annotation.schema import (
    AnnotationTaskSchema,
    AnnotationFilesSchema,
    AnnotationInfoSchema,
    TagsSchema,
    AnnotationLabelsSchema,
    TagsIdsSchema,
    AnnotationFilesInfoSchema,
    PublishAnnotationDataset,
    TaskTypeSchema,
    AnnotationTaskSimpleSchema,
    AnnotationTaskMultiSchema,
    LabelGroupIdsSchema,
    AnnotationLabelsTagSchema,
    FileTagsSchema,
)
from app.datasets.schema import DataSetListSchema
from app.label.schema import TagGroupSchema
from app.utils.api_exception import APIException
from app.utils.common import paginate_schema
from app.utils.validator import ViewFuncWarpper

annotation_management = Blueprint("annotation_management", __name__)

# ----------  工作台入口  ----------

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/workspace/<data_workspace_id>",
    view_func=ViewFuncWarpper(
        list_annotation_task_simple_view,
        description=u"列出标注信息(简化)",
        query=TaskTypeSchema,
        query_opts={"only": ("task_type",)},
        responses={
            "200": {"schema": AnnotationTaskSimpleSchema, "opts": {"many": True}, "description": u"手动标注信息"},
            "404": {"schema": APIException, "description": u"找不到对应的手动标注信息"},
        },
        tags=["annotation",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

# 暂弃用
annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/workspace/<data_workspace_id>/complex",
    view_func=ViewFuncWarpper(
        list_annotation_task_view,
        description=u"列出标注信息(详细)",
        query=TaskTypeSchema,
        query_opts={"only": ("task_type",)},
        responses={
            "200": {"schema": AnnotationTaskSchema, "opts": {"many": True}, "description": u"手动标注信息"},
            "404": {"schema": APIException, "description": u"找不到对应的手动标注信息"},
        },
        tags=["annotation",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

# ----------  多人标注入口  ----------
annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/multi",
    view_func=ViewFuncWarpper(
        list_multi_annotation_view,
        description=u"列出多人标注任务信息",
        query=TaskTypeSchema,
        query_opts={"only": ("name", "search_mode")},
        responses={
            "200": {
                "schema": paginate_schema(AnnotationTaskMultiSchema),
                "opts": {"many": True},
                "description": u"手动标注信息",
            },
            "404": {"schema": APIException, "description": u"找不到对应的手动标注信息"},
        },
        tags=["annotation",],
        check_perm={"router_name": "TeamAnnotationTaskList", "access_code": "teamAnnotation.query"},
    ),
    methods=["GET"],
)

# ----------  标注任务通用接口  ----------

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/detail/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        get_annotation_task_detail_view,
        description=u"获取标注任务详情",
        responses={
            "200": {"schema": AnnotationTaskSchema, "description": u"标注任务详情"},
            "404": {"schema": APIException, "description": u"找不到对应的标注信息"},
        },
        tags=["annotation",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/task",
    view_func=ViewFuncWarpper(
        create_annotation_task_view,
        description="创建标注任务",
        body=AnnotationTaskSchema,
        body_opts={
            "only": ("name", "data_type", "annotation_type", "task_type", "manager", "workers", "data_workspace_id")
        },
        responses={
            "201": {"schema": AnnotationTaskSchema, "description": u"添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["annotation",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.manage"},
    ),
    methods=["POST"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/task/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        delete_annotation_task_view,
        description=u"删除标注任务",
        responses={
            "200": {"description": u"删除成功"},
            "404": {"schema": APIException, "description": "手动标注不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["annotation",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.manage"},
    ),
    methods=["DELETE"],
)

# 暂弃
# annotation_management.add_url_rule(
#     rule="/v1/spaces/<space_id>/annotation_task/task/<annotation_task_id>",
#     view_func=ViewFuncWarpper(
#         update_annotation_task_view,
#         description=u"修改标注任务",
#         body=AnnotationTaskSchema,
#         body_opts={"only": ("workers",)},
#         responses={
#             "200": {"schema": AnnotationTaskSchema, "description": u"修改成功"},
#             "404": {"schema": APIException, "description": "手动标注不存在"},
#             "409": {"schema": APIException, "description": "存在冲突"},
#         },
#         tags=["annotation",],
#         check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.manage"},
#     ),
#     methods=["PATCH"],
# )


annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/taggroup",
    view_func=ViewFuncWarpper(
        list_label_group_view,
        description="列出标签组列表",
        query=TagGroupSchema,
        query_opts={"only": ("label_group_name")},
        responses={
            "200": {"schema": TagGroupSchema, "opts": {"many": True}, "description": u"标签信息"},
            "404": {"schema": APIException, "description": u"找不到对应的标签组列表"},
        },
        tags=["annotation",],
    ),
    methods=["GET"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/task/label/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        update_annotation_task_label_view,
        description=u"导入标签组",
        body=LabelGroupIdsSchema,
        body_opts={"only": ("label_group_name",)},
        responses={
            "200": {"schema": AnnotationTaskSchema, "description": u"导入成功"},
            "404": {"schema": APIException, "description": "标注任务不存在"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["annotation",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.manage"},
    ),
    methods=["PATCH"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_tags_list/task/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        get_annotation_tags_list_task_view,
        description=u"获取任务标签列表",
        responses={
            "200": {"schema": TagsSchema, "opts": {"many": True}, "description": u"获取标签列表"},
            "404": {"schema": APIException, "description": u"找不到对应获取标签x信息"},
        },
        tags=["annotation",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_file/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        get_annotation_file_view,
        description=u"获取图片缩略图列表",
        query=TagsSchema,
        query_opts={"only": ("tags", "data_workspace_id", "marked", "worker", "file_name", "search_mode")},
        responses={
            "200": {
                "schema": paginate_schema(AnnotationFilesSchema),
                "opts": {"many": True, "strict": True, "exclude": ("annotation_info", "size")},
                "description": u"成功查找文件列表",
            },
            "404": {"schema": APIException, "description": u"找不到对应的数据"},
        },
        tags=["annotation",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

# --- 任务内标签 ---
annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/label/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        create_annotation_task_tags_view,
        description=u"创建任务标签",
        body=AnnotationLabelsSchema,
        body_opts={"only": ("name",)},
        responses={
            "201": {"schema": AnnotationTaskSchema, "description": u"添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["annotation",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.manage"},
    ),
    methods=["POST"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/label/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        delete_annotation_task_tags_view,
        description=u"删除任务标签",
        query=AnnotationLabelsTagSchema,
        query_opts={"only": ("labels", "force")},
        responses={
            "201": {"schema": AnnotationLabelsSchema, "description": u"更新成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
        },
        tags=["annotation",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.manage"},
    ),
    methods=["DELETE"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/label/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        get_annotation_pictures_tags_view,
        description=u"获取标签列表",
        query=FileTagsSchema,
        query_opts={"only": ("annotation_file_id", "name", "search_mode")},
        responses={
            "200": {"schema": TagsSchema, "opts": {"many": True}, "description": u"获取成功"},
            "404": {"schema": APIException, "description": u"找不到对应获取标签x信息"},
        },
        tags=["annotation",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)


annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/file/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        get_annotation_file_list_view,
        description=u"获取标注任务资源列表",
        responses={
            "200": {
                "schema": AnnotationFilesSchema,
                "opts": {"many": True, "only": ("id", "name")},
                "description": u"成功获取标注任务资源列表",
            },
            "404": {"schema": APIException, "description": u"找不到对应的文件"},
        },
        tags=["annotation",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/file/detail/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        get_annotation_file_detail_view,
        description=u"获取图片标签详情",
        query=TagsIdsSchema,
        query_opts={"only": ("annotation_file_id", "file_name", "labels")},
        responses={
            "200": {"schema": AnnotationFilesSchema, "description": u"成功查找文件详情数据"},
            "404": {"schema": APIException, "description": u"找不到对应的文件详情数据"},
        },
        tags=["annotation",],
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["GET"],
)


annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/file/save/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        save_file_annotation_view,
        description="保存标注动作信息",
        body=AnnotationFilesInfoSchema,
        body_opts={"only": ("annotation_file_id", "marked", "property", "label_info")},
        responses={
            "201": {"schema": AnnotationInfoSchema, "description": u"添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
            "500": {"schema": APIException, "description": "服务器内部错误"},
        },
        tags=["annotation"],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["POST"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/dataset/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        publish_annotation_dataset_view,
        description=u"发布数据集",
        body=PublishAnnotationDataset,
        body_opts={
            "only": (
                "dataset_id",
                "name",
                "version",
                "description",
                "data_type",
                "annotation_type",
                "label_format",
                "dataset_type",
                "publish_method",
            )
        },
        responses={
            "201": {"schema": AnnotationInfoSchema, "description": u"发布成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
            "500": {"schema": APIException, "description": "服务器内部错误"},
        },
        tags=["annotation",],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.manage"},
    ),
    methods=["POST"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/workspace/<annotation_task_id>",
    view_func=ViewFuncWarpper(
        synchronize_dataspace_annotation_view,
        description="同步工作区数据",
        body=AnnotationTaskSchema,
        body_opts={"only": ("data_workspace_id",)},
        responses={
            "200": {"schema": AnnotationTaskSchema, "description": u"同步成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
            "500": {"schema": APIException, "description": "服务器内部错误"},
        },
        tags=["annotation"],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.manage"},
    ),
    methods=["POST"],
)


annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/task/<annotation_task_id>/reasoning",
    view_func=ViewFuncWarpper(
        ocr_algorithm_view,
        description="识别框选区域文字",
        body=AnnotationInfoSchema,
        body_opts={"only": ("index", "shapes", "image_path", "image_height", "image_width", "line_color")},
        responses={
            "201": {"schema": AnnotationInfoSchema, "description": u"添加成功"},
            "400": {"schema": APIException, "description": "请求内容无效"},
            "409": {"schema": APIException, "description": "存在冲突"},
            "500": {"schema": APIException, "description": "服务器内部错误"},
        },
        tags=["annotation"],
        audit_log=True,
        check_perm={"router_name": "DataWorkSpaceList", "access_code": "annotation.query"},
    ),
    methods=["POST"],
)

annotation_management.add_url_rule(
    rule="/v1/spaces/<space_id>/annotation_task/datasets",
    view_func=ViewFuncWarpper(
        list_annotation_datasets_view,
        description=u"列出数据集信息",
        responses={
            "200": {"schema": DataSetListSchema, "opts": {"many": True}, "description": u"数据集信息"},
            "404": {"schema": APIException, "description": u"找不到对应的数据集信息"},
        },
        tags=["annotation",],
    ),
    methods=["GET"],
)
