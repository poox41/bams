from marshmallow import Schema, fields


class GpuTypeSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    value = fields.String(required=True)
    description = fields.String()


