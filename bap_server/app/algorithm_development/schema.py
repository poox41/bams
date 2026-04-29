# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: schema.py
@Software: PyCharm
@Time    : 2022/2/10 1:37 下午
"""
from marshmallow import Schema, fields


class AlgorithmDevelopSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    description = fields.String()
    framework_id = fields.String(required=True)
    framework_name = fields.String(required=True)
    space_id = fields.String(required=True)
    project_type = fields.String(required=True)
    template_name = fields.String(required=True)
    template_id = fields.String()

    dataset_id = fields.String()
    dataset_version = fields.String(required=True)
    dataset_name = fields.String(required=True)

    upload_id = fields.String()

    container_code_path = fields.String()
    container_result_path = fields.String()
    container_dataset_path = fields.String()

    workbench_id = fields.String()
    workbench_status = fields.String()

    created_at = fields.String()
    updated_at = fields.String()
    user_id = fields.String()
    username = fields.String()


class ListAlgorithmDevelopSchema(Schema):
    id = fields.String(required=True)
    name = fields.String(required=True)
    framework_name = fields.String()
    framework_id = fields.String()
    project_type = fields.String(required=True)
    description = fields.String()
    created_at = fields.String()
    username = fields.String()


class WorkBenchSchema(Schema):
    id = fields.String()
    space_id = fields.String()
    user_id = fields.String()
    project_id = fields.String()
    framework_id = fields.String()
    workbench_type = fields.String()
    workbench_status = fields.String()
    workbench_msg = fields.String()
    dataset_id = fields.String()

    container_code_path = fields.String()
    container_result_path = fields.String()
    container_dataset_path = fields.String()

    data_in_container_path = fields.String()
    container_code_path = fields.String()
    output_path = fields.String()
    command = fields.String()
    jupyter_url = fields.String()
    container_resource_json = fields.Dict(required=True)

    created_at = fields.String()
    updated_at = fields.String()
    user_id = fields.String()
    username = fields.String()


class AlgorithmVersionSchema(Schema):
    id = fields.String()
    space_id = fields.String()
    user_id = fields.String()
    name = fields.String()
    created_at = fields.String()
    updated_at = fields.String()
    user_id = fields.String()
    username = fields.String()
    description = fields.String()
