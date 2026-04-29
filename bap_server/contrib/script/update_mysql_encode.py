#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/5/28 下午3:17
"""
from app.storage.database import create_db, db


def update_mysql_encode():
    tables = db.engine.execute("show tables")
    for table_result in tables:
        table = table_result[0]
        print(f"update encode of table {table}")
        try:
            db.engine.execute(f'ALTER TABLE {table} CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;')
        except Exception as e:
            print(e)

        # columns = db.engine.execute(
        #     """SELECT `COLUMN_NAME` FROM `INFORMATION_SCHEMA`.`COLUMNS` WHERE `TABLE_SCHEMA`='csp-1-1-1-rc6'  AND `TABLE_NAME`='action'""")
        # for column_result in columns:


if __name__ == '__main__':
    create_db()
    update_mysql_encode()
