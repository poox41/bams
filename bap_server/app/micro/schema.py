from marshmallow import Schema, fields


class MicroSchema(Schema):
    """
    获取微服务
    """

    service_name = fields.String(required=True)
    service_host = fields.String(required=True)


class MicroSearchSchema(Schema):
    """
    微服务筛选
    """

    service_type = fields.String()
