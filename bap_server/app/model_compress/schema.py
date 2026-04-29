#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 2022/3/17 11:16
"""
from marshmallow import Schema, fields, validate

from app.ai_frameworks.schema import AiFrameWorkSchema
from app.datasets.schema import DataSetSchema
from app.model_compress.model import CompressTaskType, CompressStrategyEnum
from app.model_repo.schema import ModelRepoSchema, ModelRepoVersionSchema


class ModelCompressProjectSchema(Schema):
    id = fields.String()
    name = fields.String(required=True)
    source_model_name = fields.String()
    model_repo_id = fields.String(required=True)
    model_version_id = fields.String(required=True)
    ai_framework_id = fields.String()
    ai_framework_type = fields.String()
    framework = fields.Nested(AiFrameWorkSchema, many=False, only=("name", "frame_type"))
    template_id = fields.String()
    template_type = fields.String()
    dataset_id = fields.String(required=True)
    dataset = fields.Nested(DataSetSchema, many=False, only=("name", "version"))
    dataset_name = fields.String()
    model_precision = fields.Float()
    compress_type = fields.String(
        required=True, validate=validate.OneOf([CompressTaskType.Edit, CompressTaskType.Interaction])
    )
    model_repo = fields.Nested(ModelRepoSchema, many=False, only=("model_name",))
    model_version = fields.Nested(
        ModelRepoVersionSchema,
        many=False,
        only=(
            "ai_framework_type",
            "ai_framework_name",
            "model_version",
            "model_precision",
            "model_accuracy",
            "model_net",
        ),
    )
    created_at = fields.Float()
    compress_template = fields.String()


class ModelCompressVersionSchema(Schema):
    id = fields.String(required=True)
    model_repo_id = fields.String(required=True)
    compress_source = fields.String(required=False)
    compress_version = fields.String(required=True)
    strategy = fields.String(
        required=True,
        validate=validate.OneOf(
            [CompressStrategyEnum.Distilling, CompressStrategyEnum.Pruning, CompressStrategyEnum.Quantization]
        ),
    )
    ai_framework = fields.String()
    ai_algorithm = fields.String()
    status = fields.String()
    code_from = fields.String()
    dataset_id = fields.String()
    dataset_name = fields.String()
    parent_version = fields.String(required=True)
    parent_version_id = fields.String(required=True)
    compress_parameter = fields.Raw()
    container_resource_json = fields.Raw()
    model_precision = fields.Float()
    model_accuracy = fields.Float()
    model_compression = fields.Float()
    run_command = fields.String()
    running_time = fields.Integer()
    created_at = fields.String()
    updated_at = fields.String()
    model_name = fields.String()

    running_status = fields.String()
    result_path = fields.String()
    train_msg = fields.String()
