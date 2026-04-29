from marshmallow import Schema, fields


class ModelRepoBaseSchema(Schema):
    id = fields.String()
    desc = fields.String()
    created_at = fields.String()
    updated_at = fields.String()
    user_id = fields.String()
    username = fields.String()
    version_count = fields.Integer()


class ModelRepoSchema(ModelRepoBaseSchema):
    model_name = fields.String(required=True)
    model_type = fields.String(required=True)
    desc = fields.String()


class ModelNetSchema(Schema):
    tensorflow_net = fields.List(fields.String())
    pytorch_net = fields.List(fields.String())


class ModelFileSearchSchema(Schema):
    msg = fields.String()
    status = fields.String()
    path = fields.String()


class ModelRepoVersionSchema(ModelRepoBaseSchema):
    ai_framework_id = fields.String(required=True)
    ai_framework_name = fields.String()
    ai_framework_type = fields.String()
    train_task_id = fields.String()
    model_name = fields.String()
    model_repo_id = fields.String()
    model_type = fields.String()
    model_version = fields.String(required=True)
    model_source = fields.String(required=True)
    model_net = fields.String(required=True)
    train_task_id = fields.String()
    model_file_type = fields.String()
    model_precision = fields.Float()
    model_accuracy = fields.Float()

    predict_status = fields.String()
    predict_server_id = fields.String()

    model_upload_id = fields.String()
    model_upload_path = fields.String()
    model_upload_url = fields.String()

    tag_upload_id = fields.String()
    tag_upload_path = fields.String()
    tag_upload_url = fields.String()

    setting_upload_id = fields.String()
    setting_upload_path = fields.String()
    setting_upload_url = fields.String()

    model_ver_path = fields.String()


class PredictServerSchema(Schema):
    id = fields.String()
    url = fields.String()
    container_resource_json = fields.Dict()
    name = fields.String()
    space_id = fields.String()
    model_version_id = fields.String()
    status = fields.String()
    msg = fields.String()
    predict_url = fields.String()


class ModelCompressVersionSchema(Schema):
    id = fields.String(required=True)
    model_repo_id = fields.String(required=True)
    comparess_source = fields.String(required=True)
    compress_version = fields.String(required=True)
    strategy = fields.String(required=True)
    ai_framework = fields.String()
    ai_algorithm = fields.String()
    status = fields.String()
    code_from = fields.String()
    dataset_id = fields.String()
    dataset_name = fields.String()
    parent_version = fields.String(required=True)
    parent_version_id = fields.String(required=True)
    compress_parameter = fields.Raw()
    resource = fields.Raw()
    model_precision = fields.Float()
    model_accuracy = fields.Float()
    model_compression = fields.Float()
    run_command = fields.String()
    running_time = fields.Integer()
    created_at = fields.String()
    updated_at = fields.String()
    model_name = fields.String()
