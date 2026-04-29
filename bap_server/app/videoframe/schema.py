from marshmallow import Schema, fields

from app.space.schema import SpaceSchema
from app.trains_dev.schema import ContainerResourceSchema
from app.user.schema import UserSchema


class VideoframeTaskSchema(Schema):
    """
    抽帧任务Schema
    """

    id = fields.String(required=True)
    name = fields.String()
    space_id = fields.String()
    user_id = fields.String()
    data_workspace_id = fields.String(required=True)
    video_name = fields.String(required=True)
    videoframe_temp_path = fields.String()
    videoframe_type = fields.String(required=True)
    videoframe_parameters = fields.String(required=True)
    job_config = fields.Raw()
    container_resource_json = fields.Nested(ContainerResourceSchema, required=True)
    status = fields.String()
    total = fields.Integer()
    framed = fields.Integer()
    space = fields.Nested(SpaceSchema, required=False)
    user = fields.Nested(UserSchema, required=False)

