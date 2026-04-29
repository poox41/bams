# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/10 下午3:56
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from marshmallow import Schema, fields

from app.datasets.schema import DataSetSchema
from app.ai_frameworks.schema import AiFrameWorkSchema
from app.algorithm_development.schema import AlgorithmVersionSchema


class ContainerResourceSchema(Schema):
    cpu = fields.Number(required=True)
    memory = fields.Number(required=True)
    gpu = fields.Integer()


class AlgorithmSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    project_type = fields.String()
    description = fields.String()


class TrainSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    created_at = fields.String()
    # updated_at = fields.String()
    running_status = fields.String()
    train_msg = fields.String()
    running_time = fields.String()
    end_time = fields.String()
    code_file_path = fields.String()
    dataset_file_path = fields.String()
    output_result_path = fields.String()
    # run_command = fields.String(required=True)
    container_resource_json = fields.Dict(required=False)
    downloads = fields.Dict(required=False)
    # algorithm_id = fields.String(required=True)
    # algorithm = fields.Nested(AlgorithmSchema, required=False)

    algorithm_version_id = fields.String(required=False)
    algorithm_version = fields.Nested(AlgorithmVersionSchema, required=False)
    dataset_id = fields.String(required=True)
    dataset = fields.Nested(DataSetSchema, required=False)
    framework_id = fields.String(required=True)
    framework = fields.Nested(AiFrameWorkSchema, required=False)
    model_precision = fields.Float()
    model_accuracy = fields.Float()


class CreateTrainSchema(Schema):
    name = fields.String(required=True)
    run_command = fields.String(required=True)
    algorithm_id = fields.String(required=True)
    algorithm_version_id = fields.String(required=False)
    dataset_id = fields.String(required=True)
    framework_id = fields.String(required=True)
    description = fields.String()


class ListTrainSchema(Schema):
    id = fields.String()
    name = fields.String()
    created_at = fields.String()
    running_status = fields.String()
    train_msg = fields.String()
    running_time = fields.String()
    description = fields.String()
    algorithm = fields.Nested(AlgorithmSchema)


class MonitorSchema(Schema):
    start = fields.String()
    end = fields.String()
    step = fields.String()


class TrainLogsSchema(Schema):
    container_name = fields.String(required=True)
    container_logs = fields.String()
