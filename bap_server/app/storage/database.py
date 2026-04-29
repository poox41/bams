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

from contextlib import contextmanager
import logging
import time

from alembic import command
from alembic.config import Config
from sqlalchemy.orm import sessionmaker
from sqlalchemy_utils import create_database
from app.config.common import config
from app.models.base import Base
from app.storage.db import SQLAlchemy

LOG = logging.getLogger(__name__)

db = SQLAlchemy()


@contextmanager
def global_sqlalchemy_session():
    """
    每次都是一个单独的session
    :return:
    """
    session = sessionmaker(bind=db.engine, expire_on_commit=False)()
    try:
        yield session
        session.commit()
    except:
        session.rollback()
        raise
    finally:
        session.expunge_all()
        session.close()


def sqlalchemy_session():
    """
    scoped_session
    用法:
        1.每次with都开一个子事务,退出顶层with进行提交，内部请用session.flush()提交到数据库（只在本事务内能看到效果），禁止事务内使用commit()
    例:
    with sqlalchemy_session as session:
        do1
        with sqlalchemy_session as session2:
            do2()
        with sqlalchemy_session as session2:
            do3()
    :param rollcack_and_new_session: 默认为false，如果为true，会回滚之前的session，并开一个新的session
    :return:

    """
    return db.get_session()


def sqlalchemy_query():
    """
    sqlalchemy查看
    用法：和sqlalchemy_session一致
        不再开启子事物
    """
    return db.no_transaction_session()


def init_app_webhook(app):
    # 每次请求完成后,自动提交session
    @app.after_request
    def after_clean(resp, *args, **kwargs):
        db.session.commit()
        return resp

    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db.session.remove()


def create_database(db_url, encoding):
    from sqlalchemy_utils import database_exists, create_database as origin_create_database

    if database_exists(config.DATABASE_URL):
        return

    if "mysql" in db_url:
        origin_create_database(db_url, encoding)
    else:
        origin_create_database(db_url)


def create_db(app=None):
    create_database(config.DATABASE_URL, config.DATABASE_URL_ENCODING)
    db.update_engine(config.DATABASE_URL, echo=config.SHOW_SQL)
    if app:
        init_app_webhook(app)

    # show_sql控制, 收集每一条执行sql记录存放到g对象里，最终会在接口返回报文里添加这些记录
    if config.RETURN_SQL:
        from sqlalchemy import event
        from flask import g

        @event.listens_for(db.engine, "before_cursor_execute")
        def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            conn.info.setdefault("query_start_time", []).append(time.time())

        @event.listens_for(db.engine, "after_cursor_execute")
        def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):

            total = time.time() - conn.info["query_start_time"].pop(-1)
            tmp = [parameters] if not executemany else parameters
            if not hasattr(g, "sql_log"):
                g.sql_log = []
            for i in tmp:
                g.sql_log.append({"sql": (statement % i).replace("\n", ""), "duration": f"{int(total * 1000)} ms"})


def init_db():
    if not config.DB_MIGRATION:
        Base.metadata.create_all(db.engine)
    else:
        alembic_cfg = Config(config.ALEMBIC_CONFIG)
        alembic_cfg.set_main_option("script_location", config.ALEMBIC_SCRIPT_LOCATION)
        command.upgrade(alembic_cfg, "head")
        command.stamp(alembic_cfg, "head")
