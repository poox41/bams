from flask import g, request
from flask_babel import lazy_gettext as gettext
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.micro.service import list_micro


def list_micro_view():
    """
    micro列表视图函数
    """
    service_type = request.args.get("service_type")
    return list_micro(service_type)
