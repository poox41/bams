# Copyright (c) 2019, DaoCloud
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

import time
import logging
from uuid import uuid4
from threading import Thread
from flask import Flask, g, request
from werkzeug.exceptions import HTTPException, InternalServerError
from werkzeug.wrappers import Response

from app.algorithm_development.api import algorithm_development_management
from app.audit_log.api import audit_log_management
from app.audit_log.model import ResultEnum
from app.audit_log.service import save_audit_log
from app.back_task.back_task import BackTask, back_func
from app.common.api import common_management
from app.filemanager.api import file_manager_management
from app.label.api import label_management
from app.model_compress.api import model_compress_management
from app.monitor.api import monitor_management
from app.permission.api import permission_management
from app.permission.service import init_permission
from app.quota_specification.api import quota_spec_management
from app.role.api import role_management
from app.role.service import update_space_admin
from app.config.common import config
from app.storage.database import create_db, db, init_db
from app.task.api import task_management
from app.user.init_data import setup_default_data
from app.utils.api_exception import APIException, HttpApiException
from app.utils.validator import init_common_map

LOG = logging.getLogger(__name__)


def configure_models():
    # noinspection PyUnresolvedReferences
    import app.auth.models

    # noinspection PyUnresolvedReferences
    import app.blob.models

    # noinspection PyUnresolvedReferences
    import app.datasets.models

    # noinspection PyUnresolvedReferences
    import app.ai_frameworks.models

    # noinspection PyUnresolvedReferences
    import app.organization.models

    # noinspection PyUnresolvedReferences
    import app.space.models

    # noinspection PyUnresolvedReferences
    import app.zone.models

    # noinspection PyUnresolvedReferences
    import app.settings.models

    # noinspection PyUnresolvedReferences
    import app.sso.models

    # noinspection PyUnresolvedReferences
    import app.k8s_client.models

    # noinspection PyUnresolvedReferences
    import app.schedule.models

    # noinspection PyUnresolvedReferences
    import app.scheduler.models

    # noinspection PyUnresolvedReferences
    # todo 开发中的训练功能app, 开发完成后去掉源trains相关models
    import app.trains_dev.models

    # noinspection PyUnresolvedReferences
    import app.annotation.models

    # noinspection PyUnresolvedReferences
    import app.common.models

    # noinspection PyUnresolvedReferences
    import app.model_repo.models

    # noinspection PyUnresolvedReferences
    import app.dataspace.models

    # noinspection PyUnresolvedReferences
    import app.label.models

    # noinspection PyUnresolvedReferences
    import app.micro.models

    # noinspection PyUnresolvedReferences
    import app.algorithm_development.models

    # noinspection PyUnresolvedReferences
    import app.template.models

    # noinspection PyUnresolvedReferences
    import app.category.models

    # noinspection PyUnresolvedReferences
    import app.algorithm_visualize.models

    # noinspection PyUnresolvedReferences
    import app.enhancement.models

    # noinspection PyUnresolvedReferences
    import app.videoframe.models

    # noinspection PyUnresolvedReferences
    import app.model_service.models

    # noinspection PyUnresolvedReferences
    import app.model_images.models


def configure_blueprints(flask_app):
    from app.auth.auth_api import auth_management
    from app.blob.blob_api import blob_management
    from app.organization.organization_api import organization_management
    from app.space.space_api import space_management
    from app.user.user_api import user_management
    from app.zone.zone_api import zone_management
    from app.metrics.metrics_api import metrics_management
    from app.settings.settings_api import settings_management
    from app.sso.view import sso_management
    from app.i18n.i18n import i18n_management
    from app.datasets.api import dataset_management
    from app.ai_frameworks.api import ai_framework_management
    from app.enhancement.api import enhancement_management
    from app.videoframe.api import videoframe_management

    from app.trains_dev.api import trains_dev_management
    from app.annotation.api import annotation_management
    from app.model_repo.api import model_repo_management
    from app.dataspace.api import dataspace_management
    from app.micro.api import micro_management
    from app.template.api import template_management
    from app.scheduler.api import scheduler_management
    from app.category.api import category_management
    from app.algorithm_visualize.api import algorithm_visualize_management
    from app.components_admin.api import components_admin_management
    from app.model_service.api import model_service_management
    from app.model_images.api import model_images_management

    flask_app.register_blueprint(auth_management)
    flask_app.register_blueprint(blob_management)
    flask_app.register_blueprint(dataset_management)
    flask_app.register_blueprint(ai_framework_management)
    flask_app.register_blueprint(organization_management)
    flask_app.register_blueprint(space_management)
    flask_app.register_blueprint(user_management)
    flask_app.register_blueprint(zone_management)
    flask_app.register_blueprint(metrics_management)
    flask_app.register_blueprint(settings_management)
    flask_app.register_blueprint(sso_management)
    flask_app.register_blueprint(i18n_management)
    flask_app.register_blueprint(trains_dev_management)
    flask_app.register_blueprint(annotation_management)
    flask_app.register_blueprint(monitor_management)
    flask_app.register_blueprint(common_management)
    flask_app.register_blueprint(file_manager_management)
    flask_app.register_blueprint(model_repo_management)
    flask_app.register_blueprint(dataspace_management)
    flask_app.register_blueprint(label_management)
    flask_app.register_blueprint(micro_management)
    flask_app.register_blueprint(algorithm_development_management)
    flask_app.register_blueprint(template_management)
    flask_app.register_blueprint(permission_management)
    flask_app.register_blueprint(role_management)
    flask_app.register_blueprint(quota_spec_management)
    flask_app.register_blueprint(scheduler_management)
    flask_app.register_blueprint(category_management)
    flask_app.register_blueprint(audit_log_management)
    flask_app.register_blueprint(task_management)
    flask_app.register_blueprint(model_compress_management)
    flask_app.register_blueprint(algorithm_visualize_management)
    flask_app.register_blueprint(enhancement_management)
    flask_app.register_blueprint(components_admin_management)
    flask_app.register_blueprint(videoframe_management)
    flask_app.register_blueprint(model_service_management)
    flask_app.register_blueprint(model_images_management)


def add_app_hook(app):
    @app.before_request
    def auth():
        if request.path.startswith('/v1/logout'):
            # 登出接口不需要验证token
            pass
        else:
            import app.auth.oauth2 as oauth2

            oauth2.auth()

    @app.errorhandler(APIException)
    def handler_api_exception(exception):
        return http_error_handler(exception)

    @app.errorhandler(Exception)
    def handler_all_exception(exception):
        return http_error_handler(exception)

    # 关闭swagger
    # from app.api_doc.api_doc import init_api_doc
    # init_api_doc(app)

    # fixme when flask >0.12. https://github.com/pallets/flask/blob/master/tests/test_user_error_handler.py#L151
    def http_error_handler(exception: Exception) -> Response:
        user_name = getattr(getattr(g, "user", "no login"), "name", "no login")
        if request.headers.get("Content-Type") not in ["application/json"]:
            req_data = None
        else:
            req_data = request.get_data()
        LOG.exception(
            f"http_error_handler: InternalServerError user: {user_name} method: {request.method} Url: {request.url}, Body: {req_data}"
        )
        db.session.remove()

        if isinstance(exception, APIException):
            response = exception.get_respose()
        elif isinstance(exception, HTTPException):
            response = HttpApiException(exception).get_respose()
        else:

            exception = InternalServerError(str(exception))
            response = HttpApiException(exception).get_respose()
        if response.headers.get("Content-Type") not in ["application/json"]:
            response_str = response
        else:
            response_str = "Binary Data"

        LOG.info(f"http_error_handler finish handler error: {response_str}")
        audit_log = getattr(g, "audit_log", None)
        if audit_log:
            audit_log.request_result = ResultEnum.FAILED
            audit_log.failed_reason = (
                response.json["error_info"]
                if len(response.json["error_info"]) < 2000
                else response.json["error_info"][:2000]
            )
            save_audit_log(audit_log)
        return response

    from werkzeug.exceptions import default_exceptions

    for code in default_exceptions:
        app.errorhandler(code)(http_error_handler)


def create_app():
    # noinspection PyUnresolvedReferences
    import app.utils.logger

    # i18n用于国际化
    from app.i18n.i18n import i18n

    flask_app = Flask(
        "dap-controller",
        static_folder=config.STATIC_DIR,
        static_url_path=config.REQUEST_STATIC_URL_PATH,
        template_folder=config.get_static_file_full_path("templates"),
    )

    flask_app.config["DEBUG"] = not config.PROD
    i18n(flask_app)

    with flask_app.app_context():
        # 初始化数据库
        create_db(flask_app)
        # 配置数据库 建库建表啥的
        configure_models()
        # 把上一步配置的数据库在服务器上建立起一个真正的库
        init_db()
        # 配置蓝图（建立api）
        configure_blueprints(flask_app)
        # 在数据库中设置默认数据
        setup_default_data()

    add_app_hook(flask_app)

    return flask_app


def daemon():
    # 启动线程后台执行数据插入任务
    run_back_task_thread = Thread(target=back_func, name="back_func")
    run_back_task_thread.daemon = True
    run_back_task_thread.start()


def init():
    init_permission()
    update_space_admin()
    init_common_map()


def start_worker():
    """
    执行一些定时任务或者一些必要的检查
    :return:
    """
    if config.CONFIG_NAME == "DEV":
        return
    init()
    daemon()


def run():
    from app.utils.middleware import registry_wsgi_middleware

    # 整个系统的构建Create_app()
    app = registry_wsgi_middleware(create_app())

    if config.RUN_MODEL in ("ALL", "WORKER"):
        start_worker()

    if config.RUN_MODEL in ("ALL", "CONTROLLER"):
        try:
            app.run("0.0.0.0", config.API_BACKEND_PORT, debug=config.DEBUG_MODEL, threaded=True)
        except Exception as e:
            LOG.info("Program exit unexpectly because an error {}".format(e))


if __name__ == "__main__":
    run()
