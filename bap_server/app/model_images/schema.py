from marshmallow import Schema, fields


class ModelImagesSchema(Schema):
    """
    model_images模型
    """

    id = fields.String()
    name = fields.String(required=True)
    username = fields.String()
    model_repo_id = fields.String(required=True)
    model_version_id = fields.String(required=True)
    predict_framework = fields.String()
    registry_url = fields.String(required=True)
    registry_username = fields.String(required=True)
    registry_password = fields.String(required=True)
    image_name = fields.String(required=True)
    image_version = fields.String(required=True)
    container_resource_json = fields.Dict(required=True)
    description = fields.String()
    space_id = fields.String()
    status = fields.String()
    msg = fields.String()
    created_at = fields.String()
    updated_at = fields.String()
