from marshmallow import Schema, fields


# class DataSetSchema(Schema):
#     id = fields.String()
#     name = fields.String(required=True)
#     description = fields.String(required=True)
#     owner_name = fields.String(required=True)
#     owner_id = fields.String(required=True)
#     created_at = fields.String()
#     updated_at = fields.String()
#     data_type = fields.String(required=True)
#     import_method = fields.String(required=True)
#     file_path = fields.String(required=True)
#     space_id = fields.String(required=True)
#     is_preset = fields.Bool()
#     star = fields.Boolean()


class DataSetAddressSchema(Schema):
    file_path_list = fields.Raw()
    current_tenant_dataset_address = fields.String(required=True)


class RatioSchema(Schema):
    train = fields.Float()
    valid = fields.Float()
    test = fields.Float()


class DataSetSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    version = fields.String(required=True)
    description = fields.String()
    space_id = fields.String(required=True)
    user_id = fields.String(required=True)
    user_name = fields.String(required=True)
    data_type = fields.String(required=True)
    data_number = fields.Integer()
    annotation_type = fields.String(required=True)
    label_format = fields.String()
    dataset_type = fields.String()
    import_method = fields.String()
    publish_method = fields.String()
    parent_dataset_id = fields.String()
    dataset_file_path = fields.String(required=True)
    is_publish = fields.Boolean()
    is_preset = fields.Boolean()
    dataset_file_list = fields.List(fields.String())
    labels_file_list = fields.List(fields.String())
    created_at = fields.String()
    updated_at = fields.String()


class DataSetListSchema(Schema):
    dataset_name = fields.String(required=True)
    version_datas = fields.List(fields.Nested(DataSetSchema))
