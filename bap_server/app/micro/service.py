from flask_babel import lazy_gettext as gettext
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from app.storage.database import sqlalchemy_session
from app.micro.models import MicroModel, MicroServiceType
from app.micro.schema import MicroSchema


def list_micro(service_type):
    """
    获取micro列表数据
    """

    with sqlalchemy_session() as session:
        query = (
            session.query(MicroModel)
            .filter(MicroModel.is_disable == False)
            .filter(MicroModel.service_type == service_type)
            .all()
        )
    return MicroSchema(many=True).dump(query).data, 200
