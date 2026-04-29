from marshmallow import Schema, fields


class FileDetail(Schema):
    filename = fields.String()
    filepath = fields.String()
    thumbnail_path = fields.String()
    enhancement_path = fields.String()
    file_url = fields.String()
    thumbnail_url = fields.String()
    enhancement_url = fields.String()
    file_type = fields.String()


class FilePath(Schema):
    file_paths = fields.Nested(FileDetail, required=True)
    index = fields.String()


class FileName(Schema):
    file_name = fields.String()


class DataWorkSpaceSchema(Schema):
    id = fields.String()
    space_id = fields.String()
    name = fields.String(required=True)
    source_path = fields.String(required=True)
    dst_path = fields.String()
    desc = fields.String()
    file_count = fields.Integer()
    status = fields.String()
    created_at = fields.String()
    updated_at = fields.String()
    user_id = fields.String(required=True)
    user_name = fields.String(required=True)
    data_source_type = fields.String(required=True)


class FileListSchema(Schema):
    file_list = fields.List(fields.String())


class ToolSchema(Schema):
    tool_id = fields.String()
    tool_name = fields.String()
    size = fields.String()
    icon = fields.String()
