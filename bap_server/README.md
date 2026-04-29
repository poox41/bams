# csp backend


# 开发者文档


- Python版本：Python3.6


## 模块化开发
采用flask 的blueprint 模块，每个目录一个模块
```
organization
    __init__.py
    models.py
    organization.py
    organization_api.py
    schema.py
```

# 代码格式：
请通过pycharm 进行格式化代码后在提交，格式化配置：“code Style” -> "Python" -> "Imports" ,勾选所有（'Sort import xxx','Joni "from" xxx'）
然后 `shift + command +F` 格式化代码(也可以配置保存时自动格式化，见：https://stackoverflow.com/questions/946993/intellij-reformat-on-file-save)

## api 层
目前项目通过一下结构注册api和生成api 文档，[参数信息](../app/utils/validator.py)

```
demo_management.add_url_rule(
    rule="/v1/demo_user_fields",
    endpoint="create_demo_user_fields",
    view_func=ViewFuncWarpper(
        create_demo_user_fields,
        description="创建用户字段",
        header=BasicAuthHeader,
        body=QuotaFieldSchema, body_opts={"only": ("name", "description")},
        responses={
            "201": {"schema": QuotaFieldSchema, "description": u"修改成功"},
            "400": {"schema": BadRequest, "description": "请求内容无效"},
            "409": {"schema": Conflict, "description": "存在冲突"},
        },
        tags=["demo_user_fields", ]
    ),
    methods=["POST"]
)
```

- api 文件命名为xxx_api,function 的文件为xxx 
- function 命名规范：[create/list/get/update/delete]_[]  TODO(待优化)
- function 功能：解析参数，格式转化，调用service层（除非需要为别的模块引用) 处理逻辑，返回数据
- function 建议统一返回model,model不需要手动通过Schema 转化为dict. TODO(待优化) --参考flask-restful 或spring restful
- function 默认通过function 返回code， 可以指定(通过g?) 命名的[create/list/get/update/delete]生成[201/200/200/200/204] [session](https://www.w3.org/Protocols/rfc2616/rfc2616-sec10.html)

- error 规范 统一错误Schema 见 [APIException.get_respose](../app/utils/api_exception.py)
- Schema 使用见： http://marshmallow.readthedocs.io/en/latest/quickstart.html


## service 层
- 如果只是模块内使用，写到function文件即可， 如果需要被别的模块使用，建议单独作为一个文件xxx_service
- sqlalchemy  [tutorial](http://docs.sqlalchemy.org/en/latest/orm/tutorial.html) [query](http://docs.sqlalchemy.org/en/latest/orm/session_basics.html#basics-of-using-a-session) [session](http://docs.sqlalchemy.org/en/latest/orm/session.html)
- 分页
```
#分页序列化
response = {
   "200": {"schema": paginate_schema(xxxSchema), "opts": {"exclude": ["id", "created_at"]}
}
# 声明query或列表数据
q = session.query(xx).filter()
# 执行query
p = PaginationHandler(q)
# orm查询结果
p.data
# 直接返回p
return p
```
- 事务：with sqlalchemy_session() as session: 只在顶层开启子事务，如果是嵌套，返回顶层事务，
   因此，为了能够在任何时候出现异常全部回滚，请使用session.flush()提交，
   永远不用在嵌套session内执行session.commit()，会打乱整个嵌套事务，并且也不一定会生效，如果真的需要立即提交，让下一个新的事务能够看到效果。做法：1.保证with是顶层with，这样会自动提交；2.使用global_sqlalchemy_session(尽量少用，因为是开了一个新的session，本事务会看不到效果，并且不知道会不会有后果)
   注： session.flush() 把客户端尚未发送到数据库服务器的SQL语句发送过去，commit就是告诉数据库服务器提交事务，即：flush之后你才能在这个Session中看到效果，而commit之后你才能从其它Session中看到效果。
sqlalchemy 事务处理
```
#开始一个子事务： SAVEPOINT sa_savepoint_1
session.begin_nested()
try:
  do()
  #提交一个子事务(只是删除sa_savepoint_1，并没有提交或回滚): RELEASE SAVEPOINT sa_savepoint_1
  session.commit()
except:
  #撤回一个子事务（回滚sa_savepoint_1内的操作）: RELEASE SAVEPOINT sa_savepoint_1
  session.rollback()
```
# model 层

- 命名: [单数](https://stackoverflow.com/questions/338156/table-naming-dilemma-singular-vs-plural-names) 如果是关联表 xxx_xxx_mapper
- 级联： [lazy](http://docs.sqlalchemy.org/en/latest/orm/loading_relationships.html)
- migration, 在发布版本时，生成新版本的migration，注意确认，保证：1.不会删除老的字段数据，2.降级内的处理删除
- 乐观锁 http://docs.sqlalchemy.org/en/latest/orm/versioning.html
- orm 不检测对象更新 see https://stackoverflow.com/questions/29830229/force-object-to-be-dirty-in-sqlalchemy
```
from sqlalchemy.orm.attributes import flag_modified
flag_modified(obj, data_field_name)
```

# i18n
## mac 安装gettext
```
#see https://github.com/Homebrew/legacy-homebrew/issues/7621
brew link gettext
```
falsk
- [Flask-Babel](https://pythonhosted.org/Flask-Babel/)

翻译
```
每次翻译：根据python，自动找配置
pybabel extract -F static/i18n/babel.cfg -k lazy_gettext -o static/i18n/messages.pot .

#如果翻译文件没有生成过，执行
pybabel init -i static/i18n/messages.pot -d static/i18n/ -l en
pybabel init -i static/i18n/messages.pot -d static/i18n/ -l zh_CN
#如果翻译文件已经生成过，更新，更新只会更新进行新增或删除的配置，如果已经存在，不会更新翻译内容
pybabel update -i static/i18n/messages.pot -d static/i18n/
编译成mo 文件
pybabel compile -d static/i18n/
```

注:


# 依赖项注意

## 库

. imagemagick 做图像的缩略图的转换
