import os

from .base_config import Base, str2bool


class DevConfig(Base):
    CONFIG_NAME = "DEV"

    DATABASE_MYSQL_URL = os.getenv("DATABASE_MYSQL_URL", "root:dangerous@10.50.120.5:30972/demo")

    PROD = str2bool(os.getenv("PROD", "False"))

    # dap-server
    DAP_SERVER_HOST = os.getenv("DAP_SERVER_HOST", "10.50.120.5:38449")

    # db
    DATABASE_URL = os.getenv("DATABASE_URL", f"mysql+aiomysql://{DATABASE_MYSQL_URL}?charset=utf8mb4")
    SHOW_SQL = str2bool(os.getenv("SHOW_SQL", "True"))
