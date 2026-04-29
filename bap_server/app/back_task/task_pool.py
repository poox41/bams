from concurrent.futures import ThreadPoolExecutor

from app.config.common import config

task_pool = ThreadPoolExecutor(max_workers=config.MAX_POOL_WORKER)
