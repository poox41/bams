from marshmallow import Schema, fields

from app.model_repo.schema import ModelRepoSchema, ModelRepoVersionSchema


class ModelApiConfigSchema(Schema):
    health_detect = fields.String()
    metadata = fields.String()
    predict_service = fields.String()


class ModelServiceBaseSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    username = fields.String()
    model_repo_id = fields.String(required=True)
    model_version_id = fields.String(required=True)
    predict_framework = fields.String()
    service_type = fields.String()
    container_resource_json = fields.Dict(required=True)
    description = fields.String()
    space_id = fields.String()
    status = fields.String()
    msg = fields.String()
    created_at = fields.String()
    updated_at = fields.String()


class ModelServiceListSchema(ModelServiceBaseSchema):
    model_repo = fields.Nested(ModelRepoSchema)
    model_version = fields.Nested(ModelRepoVersionSchema)


class ModelServiceDetailSchema(ModelServiceListSchema):
    host_url = fields.String()
    health_url = fields.String()
    template_code = fields.String()
    api_paths = fields.List(fields.Dict())
