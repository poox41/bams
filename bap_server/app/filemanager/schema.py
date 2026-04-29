from marshmallow import Schema, fields


class FileManagerSchema(Schema):
    space_id = fields.String(required=True)
    space_name = fields.String()
    file_manager_url = fields.String()
    status = fields.String()
