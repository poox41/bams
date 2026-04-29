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

"""
api-base管理工具
用法:
    python manage.py [command] [args]
创建app：
    描述：创建一个符合python项目组规范的app module
    command: startapp
    args: app_name 模块名
创建i18n翻译：
    描述：通过flask-babel自动生成或编译翻译文件
    command: babel
    args:
        add: 添加翻译文件，之后需要手动去给翻译文件增加中文翻译
        run: 编译翻译文件
"""

import os
import sys


class ManagementUtility:
    """
    管理程序类
    """

    def __init__(self, argv=None):
        self.argv = argv
        # 项目名
        self.prog_name = os.path.basename(self.argv[0])

    def main_help_text(self):
        """
        帮助文档
        """
        desc = CommandBase.get_command_desc()
        out = "支持命令:\n"
        for k, v in desc.items():
            out = out + " " * 4 + k + ": "
            if isinstance(v, list):
                out += "\n" + "\n".join([" " * 8 + i for i in v]) + "\n"
            else:
                out += v + "\n"
        return out + "\n"

    def fetch_command(self, subcommand):
        commands = CommandBase.get_commands()
        try:
            return commands[subcommand]
        except KeyError:
            sys.stderr.write("Unknown command: %r\nType '%s help' for usage.\n" % (subcommand, self.prog_name))
            sys.exit(1)

    def execute(self):
        """
        执行command
        """
        try:
            command = self.argv[1]
        except IndexError:
            command = "help"
        if command == "help":
            sys.stdout.write(self.main_help_text())
            sys.exit(0)
        executor = self.fetch_command(command)
        executor(*self.argv[2:])


class CommandMetaclass(type):
    registry_commands = dict()
    commands_desc = dict()

    def __new__(cls, name, bases, attrs):
        obj = type.__new__(cls, name, bases, attrs)
        if name == "CommandBase":
            return obj

        command_str = name
        command_desc = "..."
        executor = None
        for k, v in attrs.items():
            if k == "execute":
                executor = obj.execute
            # 指定命令名
            if k == "command_str":
                command_str = v
            # 指定命令描述
            if k == "command_desc":
                command_desc = v
        cls.registry_commands[command_str] = executor
        cls.commands_desc[command_str] = command_desc
        return obj


class CommandBase(object, metaclass=CommandMetaclass):
    """
    command基类，所有的继承类只能实现类方法
    """

    @classmethod
    def get_commands(cls):
        return CommandMetaclass.registry_commands

    @classmethod
    def get_command_desc(cls):
        return CommandMetaclass.commands_desc

    @classmethod
    def execute(cls, *args, **kwargs):
        """
        子类必须实现execute方法
        """
        raise NotImplementedError


def str2camel(string):
    """
    字符串转驼峰
    """
    return "".join(list(map(lambda x: x.capitalize(), string.split("_"))))


class StartAppCommand(CommandBase):
    """
    自动生成标准模块代码
    """

    # 命令
    command_str = "startapp"
    # 命令描述
    command_desc = ["[app_name]: 自动生成app名称为[app_name]标准模块代码"]

    app_name = "test"
    root = "./app"
    copyright_str = """"""

    @classmethod
    def execute(cls, app_name):
        cls.app_name = app_name
        cls.init_dir()
        cls.add_api_file()
        cls.add_controller_file()
        cls.add_model_file()
        cls.add_scheme_file()
        cls.add_view_file()
        print("create app ' %s ' success" % app_name)

    @classmethod
    def init_dir(cls):
        """
        创建目录和init文件
        """
        cls.root = os.path.join(cls.root, cls.app_name)
        if os.path.exists(cls.root):
            sys.stderr.write(f"app {cls.app_name} 已经存在")
            sys.exit(1)
        os.makedirs(cls.root)
        with open(os.path.join(cls.root, "__init__.py"), "w") as f:
            f.write(cls.copyright_str)

    @classmethod
    def add_api_file(cls):
        """
        创建目录和init文件
        """
        file_lines = [
            "from flask import Blueprint",
            "from app.utils.validator import ViewFuncWarpper",
            f"from app.{cls.app_name}.schema import {str2camel(cls.app_name)}Schema",
            f"from app.{cls.app_name}.view import list_{cls.app_name}_view",
            "",
            f'{cls.app_name}_management = Blueprint("{cls.app_name}_management", __name__)',
            "",
            f"{cls.app_name}_management.add_url_rule(",
            f'    rule="/v1/{cls.app_name}",',
            f'    endpoint="list_{cls.app_name}",',
            "    view_func=ViewFuncWarpper(",
            f"        list_{cls.app_name}_view,",
            f'        description=u"列出{cls.app_name}信息",',
            "        responses={",
            '            "200": {',
            f'                "schema": {str2camel(cls.app_name)}Schema,',
            '                "opts": {"many": True}',
            "            }",
            "        },",
            f'        tags=["{cls.app_name}"],',
            "    ),",
            '    methods=["GET"]',
            ")",
            "",
        ]
        api_file_path = os.path.join(cls.root, "api.py")
        with open(api_file_path, "w") as f:
            f.write(cls.copyright_str)
            f.write("\n".join(file_lines))

    @classmethod
    def add_model_file(cls):
        """
        创建模型文件
        """
        file_lines = [
            "from uuid import uuid4",
            "from sqlalchemy import Column, JSON, String",
            "from app.models.base import Base",
            "",
            "",
            f"class {str2camel(cls.app_name)}Model(Base):",
            '    """',
            f"    {cls.app_name}列表视图函数",
            '    """',
            f'    __tablename__ = "{cls.app_name}"',
            "    id = Column(String(255), primary_key=True, default=lambda: str(uuid4()))",
            "",
        ]
        api_file_path = os.path.join(cls.root, "models.py")
        with open(api_file_path, "w") as f:
            f.write(cls.copyright_str)
            f.write("\n".join(file_lines))

    @classmethod
    def add_scheme_file(cls):
        """
        创建schema文件
        """
        file_lines = [
            "from marshmallow import Schema, fields",
            "",
            "",
            f"class {str2camel(cls.app_name)}Schema(Schema):",
            '    """',
            f"    {cls.app_name}模型",
            '    """',
            "    id = fields.String(required=False)",
            "",
        ]
        api_file_path = os.path.join(cls.root, "schema.py")
        with open(api_file_path, "w") as f:
            f.write(cls.copyright_str)
            f.write("\n".join(file_lines))

    @classmethod
    def add_view_file(cls):
        """
        创建view文件
        """
        file_lines = [
            "from flask import g, request",
            "from flask_babel import lazy_gettext as gettext",
            "from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException",
            f"from app.{cls.app_name}.service import list_{cls.app_name}",
            "",
            "",
            f"def list_{cls.app_name}_view():",
            '    """',
            f"    {cls.app_name}列表视图函数",
            '    """',
            f"    return list_{cls.app_name}()",
            "",
        ]
        api_file_path = os.path.join(cls.root, f"view.py")
        with open(api_file_path, "w") as f:
            f.write(cls.copyright_str)
            f.write("\n".join(file_lines))

    @classmethod
    def add_controller_file(cls):
        """
        创建controller文件
        """
        file_lines = [
            "from flask_babel import lazy_gettext as gettext",
            "from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException",
            "from app.storage.database import sqlalchemy_session",
            f"from app.{cls.app_name}.models import {str2camel(cls.app_name)}Model",
            f"from app.{cls.app_name}.schema import {str2camel(cls.app_name)}Schema",
            "",
            "",
            f"def list_{cls.app_name}():",
            '    """',
            f"    获取{cls.app_name}列表数据",
            '    """',
            "    with sqlalchemy_session() as session:",
            f"        query = session.query({str2camel(cls.app_name)}Model).all()",
            f"    return {str2camel(cls.app_name)}Schema(many=True).dump(query).data, 200",
            "",
        ]
        api_file_path = os.path.join(cls.root, "service.py")
        with open(api_file_path, "w") as f:
            f.write(cls.copyright_str)
            f.write("\n".join(file_lines))


class FlaskBabelCommand(CommandBase):
    """
    i18n翻译
    """

    # 命令
    command_str = "babel"
    # 命令描述
    command_desc = ["add: 生成翻译文件", "run: 编译翻译文件"]

    @classmethod
    def execute(cls, action):
        if action == "add":
            cls.add_babel()
        elif action == "run":
            cls.run_babel()

    @classmethod
    def add_babel(cls):
        """
        创建翻译文件
        """
        if os.system("pybabel extract -F static/i18n/babel.cfg -k lazy_gettext -o static/i18n/messages.pot ./app"):
            sys.stderr.write("生成messages.pot文件失败\n")
            sys.exit(1)
        # 是否已经创建了翻译文件
        if not os.path.exists("static/i18n/zh"):
            if os.system("pybabel init -i static/i18n/messages.pot -d static/i18n/ -l zh_Hans_CN"):
                sys.stderr.write("生成翻译文件失败\n")
                sys.exit(1)
        if os.system("pybabel update -i static/i18n/messages.pot -d static/i18n/"):
            sys.stderr.write("更新翻译文件失败\n")
            sys.exit(1)
        sys.stdout.write("\n***************** ")
        sys.stdout.write("生成翻译文件成功，需要更新文件: static/i18n/zh_Hans_CN/LC_MESSAGES/messages.po")
        sys.stdout.write(" *****************\n")

    @classmethod
    def run_babel(cls):
        """
        编译翻译文件
        """
        if os.system("pybabel compile -d static/i18n/"):
            sys.stderr.write("生成messages.pot文件失败")
            sys.exit(1)
        sys.stdout.write("\n***************** ")
        sys.stdout.write("编译成功")
        sys.stdout.write(" *****************\n")


def execute_from_command_line(argv=None):
    """
    创建管理工具实例，并执行命令
    """
    utility = ManagementUtility(argv)
    utility.execute()


if __name__ == "__main__":
    execute_from_command_line(sys.argv)
