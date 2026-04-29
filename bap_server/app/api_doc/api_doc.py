# Copyright (c) 2017, DaoCloud
#
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without modification,
# are permitted provided that the following conditions are met:
#
#     * Redistributions of source code must retain the above copyright notice,
#       this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright notice,
#       this list of conditions and the following disclaimer in the documentation
#       and/or other materials provided with the distribution.
#     * Neither the name of csp nor the names of its contributors
#       may be used to endorse or promote products derived from this software
#       without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
# CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
# EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
# PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
# PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
# LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
# NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

import logging

from apispec import APISpec
from apispec.ext.marshmallow import openapi
from flask import jsonify, render_template, request
from marshmallow import fields

from app.utils.validator import ViewFuncWarpper

LOG = logging.getLogger(__name__)
DEFAULT_PATH_FIELD = fields.Str()
API_TITLE = "DaoCloud AI Platform API Reference"
OPEN_API_TITLE = "CSP Platform OPEN API Reference"
api_spec = APISpec(
    title=API_TITLE,
    version='1.0.0',
    plugins=(
        'apispec.ext.marshmallow',
    ),
    basePath="/v1"
)
openapi_spec = APISpec(
    title=API_TITLE,
    version='1.0.0',
    plugins=(
        'apispec.ext.marshmallow',
    ),
    basePath="/v1"
)

swagger = openapi.OpenAPIConverter(api_spec.openapi_version)


def _get_parameters(url_rule, view_func):
    parameters = []
    if view_func.body:
        schema = swagger.schema2jsonschema(view_func.body_schema)
        parameters.append(
            {
                "name": "body",
                "in": "body",
                "schema": schema
            }
        )

    if view_func.header:
        fields = swagger.schema2jsonschema(view_func.header_schema).get('properties', {}).keys()
        for name, field in view_func.header_schema.fields.items():
            if name not in fields:
                break
            parameter = swagger.field2parameter(field=field, name=name, default_in="header")
            parameters.append(parameter)
    if view_func.query:
        fields = swagger.schema2jsonschema(view_func.query_schema).get('properties', {}).keys()
        for name, field in view_func.query_schema.fields.items():
            if name not in fields:
                break
            parameter = swagger.field2parameter(field=field, name=name, default_in="query")
            parameters.append(parameter)

    for path_params in url_rule.arguments:
        parameter = swagger.field2parameter(field=DEFAULT_PATH_FIELD, name=path_params, default_in="path")
        parameters.append(parameter)

    if view_func.files:
        for file_param, schema in view_func.files.items():
            parameters.append(
                {
                    "name": file_param,
                    "in": "formData",
                    "description": "" if schema.get("description", None) is None else schema.get("description",
                                                                                                 None),
                    "required": schema.get("required", False),
                    "type": "file"
                }
            )
    return parameters


def _get_responses(view_func):
    responses = {}
    for code, schema in view_func.responses.items():
        responses[code] = {
            "description": schema.get("description")
        }
        if schema.get("schema", None):
            responses[code]['schema'] = swagger.schema2jsonschema(schema.get("schema"))
    return responses


def init_api_doc(app):
    for url_rule in app.url_map.iter_rules():
        view_func = app.view_functions.get(url_rule.endpoint)
        if not isinstance(view_func, ViewFuncWarpper) or not view_func.responses:
            continue
        parameters = _get_parameters(url_rule, view_func)
        operations = {
            method.lower(): {
                "summary": view_func.description,
                "description": view_func.description,
                "parameters": parameters,
                "tags": view_func.tags,
                "consumes": "- multipart/form-data" if view_func.files else "application/json",
                "responses": _get_responses(view_func)
            } for method in url_rule.methods if method.lower() != "options" and method.lower() != "head"
        }

        try:
            if "/openapi" in url_rule.rule:
                openapi_spec.add_path(url_rule.rule.replace("<", "{").replace(">", "}"), operations=operations)
            else:
                api_spec.add_path(url_rule.rule.replace("<", "{").replace(">", "}"), operations=operations)

        except Exception as e:
            LOG.exception(f"add api path {url_rule.rule} {operations} error:")

    app.add_url_rule(
        rule="/v1/api.json",
        view_func=ViewFuncWarpper(
            api,
            header=None,
            description=u"获取此项目的遵循 Swagger Spec 的 API 文档",
        ),
        methods=["GET"],
    )
    app.add_url_rule(
        rule="/v1/openapi.json",
        view_func=ViewFuncWarpper(
            openapi,
            header=None,
            description=u"获取此项目的遵循 Swagger Spec 的 API 文档",
        ),
        methods=["GET"],
    )

    app.add_url_rule(
        rule="/v1/doc.html",
        view_func=api_doc,
        methods=["GET"]
    )

    app.add_url_rule(
        rule="/v1/opendoc.html",
        view_func=openapi_doc,
        methods=["GET"]
    )

    app.add_url_rule(
        rule="/",
        view_func=ViewFuncWarpper(
            home,
            header=None,
            description=u"home",
        ),
        methods=["GET"]
    )


def home():
    return jsonify({"Cloud Service Platform API": "v1"})


def api():
    api_doc_dict = api_spec.to_dict()
    if request.args.get('host'):
        api_doc_dict['host'] = request.args.get('host')
    return jsonify(api_doc_dict)


def api_doc():
    return render_template("api_doc/api_redoc.html", api_title=API_TITLE)


def openapi_doc():
    return render_template("api_doc/openapi_redoc.html", api_title=OPEN_API_TITLE)


def openapi():
    api_doc_dict = openapi_spec.to_dict()
    if request.args.get('host'):
        api_doc_dict['host'] = request.args.get('host')
    return jsonify(api_doc_dict)
