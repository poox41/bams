from marshmallow import Schema, fields

from app.space.schema import SpaceSchema
from app.trains_dev.schema import ContainerResourceSchema
from app.user.schema import UserSchema


class EnhancedParametersSchema(Schema):
    # 色调
    hue = fields.Integer()
    # 对比度
    contrast = fields.Integer()
    # 自然饱和度
    vibrance = fields.Integer()
    # 锐化
    sharpen = fields.Integer()
    # 亮度
    brightness = fields.Integer()
    # 饱和度
    saturation = fields.Integer()
    # 曝光
    exposure = fields.Integer()


class EnhancementTaskSchema(Schema):
    id = fields.String(required=True)
    name = fields.String()
    space_id = fields.String()
    user_id = fields.String()
    data_workspace_id = fields.String(required=True)
    enhancement_temp_path = fields.String()
    job_config = fields.Raw()
    enhanced_parameters = fields.Nested(EnhancedParametersSchema, required=True)
    container_resource_json = fields.Nested(ContainerResourceSchema, required=True)
    status = fields.String()
    total = fields.String()
    enhanced = fields.String()
    created_at = fields.String()
    updated_at = fields.String()
    begin_index = fields.Integer()
    end_index = fields.Integer()
    space = fields.Nested(SpaceSchema, required=False)
    user = fields.Nested(UserSchema, required=False)


class EnhancementPictureSchema(Schema):
    id = fields.String(required=True)
    name = fields.String(required=True)
    path = fields.String(required=True)
    enhancement_path = fields.String(required=True)
    index = fields.String()
    enhancement_task_id = fields.String(required=True)
    is_enhanced = fields.Boolean()
    enhancement_info = fields.Raw()
    created_at = fields.String()
    updated_at = fields.String()
