import time
from fastapi import FastAPI
from starlette.requests import Request

from .fastapi_globals import GlobalsMiddleware, g
from .tracer_middleware import TracerMiddleware
from fastapi.middleware.cors import CORSMiddleware


def register_http_middleware(app: FastAPI):
    """
    add middleware
    """
    # use g.tracer for get sqla session
    app.add_middleware(TracerMiddleware)

    # use g.db for get sqla session
    # app.add_middleware(DbSessionMiddleware)

    # the global object: g
    app.add_middleware(GlobalsMiddleware)

    # 跨域处理
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
