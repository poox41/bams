#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: jianfei.zhang
@contact: jianfei.zhang@daocloud.io
@time: 22/1/18 下午12:15
"""
import json

import yaml

from app.utils.enums import EnumType

from app.config.common import config
from app.permission.models import Permission
from app.permission.schema import DirectorySchema, MenuSchema, ButtonSchema
from app.storage.database import sqlalchemy_session


class PermissionType(EnumType):
    dir = 'DIRECTORY'
    menu = 'MENU'
    button = 'BUTTON'


def init_permission():
    with sqlalchemy_session() as session:
        session.query(Permission).delete()
        with open(config.DEFAULT_PERMISSIONS, 'r', encoding='utf-8', errors='ignore') as permission:
            load_dict = yaml.safe_load(permission)
            save_permission(load_dict, session)
        session.flush()


# 保存权限数据
def save_permission(load_dict, session):
    i = 1
    # 目录 id = 1
    for directory in load_dict:
        dir_permission = Permission(
            id=str(i),
            name=directory['title'],
            route_name=directory['code'],
            icon_class=directory['class'],
            permission_type=PermissionType.dir
        )
        session.add(dir_permission)
        j = 1
        # 菜单 id = 1-1
        if 'child' not in directory:
            i += 1
            j += 1
            continue
        for menu in directory['child']:
            menu_id = str(i) + "-" + str(j)
            menu_permission = Permission(
                id=menu_id,
                name=menu['name'],
                icon_class=menu['class'],
                route_name=menu['code'],
                permission_type=PermissionType.menu,
                parent_id=dir_permission.id
            )
            session.add(menu_permission)
            k = 1
            # 按钮 id = 1-1-1
            if 'button' not in menu:
                j += 1
                k += 1
                continue
            for button in menu['button']:
                button_permission = Permission(
                    id=menu_id + "-" + str(k),
                    name=button['name'],
                    route_name=menu_permission.route_name,  # 用于接口权限
                    access_code=button['accessCode'],
                    permission_type=PermissionType.button,
                    parent_id=menu_permission.id
                )
                session.add(button_permission)
                k += 1
            j += 1
        i += 1


def permission_list():
    """权限树"""
    with sqlalchemy_session() as session:
        directories = session.query(Permission).filter(Permission.permission_type == PermissionType.dir).all()
        if not directories:
            return
        dir_schema = DirectorySchema(many=True).dump(directories).data
        for directory in dir_schema:
            dir_menus = session.query(Permission).filter(Permission.permission_type == PermissionType.menu,
                                                         Permission.parent_id == directory['id']).all()
            menu_schema = MenuSchema(many=True).dump(dir_menus).data
            directory['menu'] = menu_schema
            for menu in directory['menu']:
                menu_buttons = session.query(Permission).filter(
                    Permission.permission_type == PermissionType.button,
                    Permission.parent_id == menu['id']).all()
                menu['button'] = ButtonSchema(many=True).dump(menu_buttons).data
        return dir_schema
