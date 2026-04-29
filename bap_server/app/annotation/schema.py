from marshmallow import Schema, fields


class WorkersSchema(Schema):
    id = fields.String(required=True)
    username = fields.String(required=True)
    total = fields.Integer()
    annotated = fields.Integer()


class AnnotationTaskSimpleSchema(Schema):
    id = fields.String(required=True)
    name = fields.String(required=True)
    task_type = fields.String(required=True)


class AnnotationTaskMultiSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    status = fields.String()
    user_name = fields.String()
    task_type = fields.String()
    manager = fields.String(required=True)
    workers = fields.Nested(WorkersSchema, many=True)
    data_workspace_id = fields.String(required=True)
    workspace_name = fields.String(required=True)
    created_at = fields.String()
    updated_at = fields.String()


class AnnotationTaskSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    source_path = fields.String()
    total = fields.Integer()
    status = fields.String()
    task_type = fields.String(required=True)
    annotation_type = fields.String(required=True)
    data_type = fields.String(required=True)
    annotated = fields.Integer()
    label_used = fields.Raw()
    parent_annotation_task_id = fields.String()
    manager = fields.String(required=True)
    workers = fields.Nested(WorkersSchema, many=True)
    data_workspace_id = fields.String(required=True)
    workspace_name = fields.String(required=True)
    space_id = fields.String(required=True)
    user_id = fields.String(required=True)
    user_name = fields.String(required=True)
    created_at = fields.String()
    updated_at = fields.String()


class AnnotationFilesSchema(Schema):
    id = fields.String(required=True)
    name = fields.String(required=True)
    path = fields.String(required=True)
    index = fields.Integer(required=True)
    annotation_task_id = fields.String()
    created_at = fields.String()
    updated_at = fields.String()
    property = fields.Raw()
    marked = fields.Boolean()
    thumbnail_path = fields.String(required=True)
    file_paths = fields.Raw(required=True)
    tags = fields.String()
    data_workspace_id = fields.String()


class AnnotationLabelsSchema(Schema):
    id = fields.String(required=True)
    name = fields.String(required=True)
    annotation_info = fields.Raw(required=True)
    annotation_file_id = fields.String(required=True)
    annotation_task_id = fields.String(required=True)


class AnnotationLabelsTagSchema(Schema):
    labels = fields.List(fields.String(), required=True)
    force = fields.String(required=True)


class ShapesSchema(Schema):
    points = fields.Raw(required=True)
    shape_type = fields.String(required=True)
    shape_text = fields.String(required=False)
    line_color = fields.String(required=True)


class TagsSchema(Schema):
    tags = fields.String()
    marked = fields.String()
    worker = fields.String()
    data_workspace_id = fields.String(required=True)
    file_name = fields.String()
    search_mode = fields.String()


class FileTagsSchema(Schema):
    annotation_file_id = fields.String()
    name = fields.String()
    search_mode = fields.String()


class TagsIdsSchema(Schema):
    annotation_file_id = fields.String(required=False)
    file_name = fields.String(required=False)
    labels = fields.String()


class TaskTypeSchema(Schema):
    task_type = fields.String(required=False)


class TagsNameSchema(Schema):
    tags_name = fields.String(required=False)
    force = fields.String(required=False)


# class AnnotationInfoSchema(Schema):
#     index = fields.String(required=True)
#     image_path = fields.String(required=True)
#     line_color = fields.Raw(required=True)
#     image_width = fields.String(required=True)
#     image_height = fields.String(required=True)
#     shapes = fields.Nested(ShapesSchema, many=True, required=True)


class AnnotationInfoIdSchema(Schema):
    tag_id = fields.Raw(required=False)


class AnnotationInfoSchema(Schema):
    id = fields.String(required=False)
    name = fields.Raw(required=False)
    shapes = fields.Nested(ShapesSchema, many=True, required=True)


class AnnotationFilesInfoSchema(Schema):
    annotation_file_id = fields.Raw(required=True)
    marked = fields.Boolean(required=True)
    property = fields.Raw(required=True)
    label_info = fields.Raw(fields.Nested(AnnotationInfoSchema, many=True, required=True))


class PublishAnnotationDataset(Schema):
    publish_type = fields.String(required=True)
    dataset_id = fields.String()
    name = fields.String(required=True)
    description = fields.String(required=False)
    data_type = fields.String(required=True)
    import_method = fields.String(required=True)
    file_path = fields.String(required=False)


class LabelGroupIdsSchema(Schema):
    label_group_name = fields.List(fields.String())
