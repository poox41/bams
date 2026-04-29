
from sqlalchemy import select, insert
from core.middleware import g
from core.schema import paginate_handler
from core.utils.api_exception import NotFoundException
from core.i18n import gettext
from app.predictor.models import Predictor


async def do_img_detect_predictor(page: int, limit: int):
    stmt = select(Predictor)
    return await paginate_handler(page=page, limit=limit, db=g.db, stmt=stmt)
