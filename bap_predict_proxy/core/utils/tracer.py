import time

from functools import wraps
from core.middleware.fastapi_globals import g


def async_collect_duration(f):
    @wraps(f)
    async def wrapper(*args, **kwargs):
        start = time.time()
        r = await f(*args, **kwargs)
        end = time.time()
        g.tracer[f.__name__] = {"duration": end - start}
        return r

    return wrapper


def sync_collect_duration(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        start = time.time()
        r = f(*args, **kwargs)
        end = time.time()
        if not g.duration:
            g.duration = {}
        else:
            g.tracer[f.__name__] = {"duration": end - start}
        return r

    return wrapper