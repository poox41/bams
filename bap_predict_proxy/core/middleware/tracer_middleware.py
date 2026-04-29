import logging
from starlette.types import ASGIApp, Receive, Scope, Send
from . import g


class TracerMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "lifespan":
            g.tracer = {}
            await self.app(scope, receive, send)
            logging.info(g.tracer)
        else:
            await self.app(scope, receive, send)
