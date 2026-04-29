from marshmallow import Schema, fields

from app.user.schema import UserSchema


class TokenSchema(Schema):
    code = fields.String(required=True)
    oauth_type = fields.String(required=True)
    redirect_uri = fields.String(required=True)


class RefreshTokenSchema(Schema):
    refresh_token = fields.String(required=True)
    oauth_type = fields.String()


class TokenResponseSchema(Schema):
    userinfo = fields.Nested(many=False, nested=dict)
    access_token = fields.String()
    oauth_type = fields.String()
    refresh_token = fields.String()


class OAuthUserRelSchema(Schema):
    oauth_user_id = fields.String(required=True)
    oauth_type = fields.String(required=True)
    access_token = fields.String(required=True)
    username = fields.String(required=True)
    password = fields.String(required=True)


class TenantSchema(Schema):
    id = fields.String()
    name = fields.String()
    short_name = fields.String()
    tenant_role = fields.String()
    description = fields.String()


class TokenUserinfoSchema(Schema):
    userinfo = fields.Nested(nested=UserSchema, many=False)
    tenant_list = fields.Nested(nested=TenantSchema, many=True)

