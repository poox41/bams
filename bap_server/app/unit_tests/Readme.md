# 运行testcase

运行需要以下环境:  mysql>=5.6,python>=3.6.4

# 测试
```
#run mysql
export PYTHONPATH=`pwd`
export CONFIG_NAME=UNIT_TEST
pytest 
```

## docker run

```
 docker build -f Dockerfile.unittest -t csp_unit_test .
 docker run --rm -e CONFIG_NAME=UNIT_TEST csp_unit_test 
```
或
```shell
docker run -it -v `pwd`:/usr/src/app/ daocloud.io/daozzg/python_mysql:python3.6_mysql_5.6 bash
mkdir -p /var/run/mysqld && chown -R mysql:mysql /var/lib/mysql /var/run/mysqld
service mysql start
mysqladmin --silent --wait=30 ping || exit 1

pip3 install -i https://mirrors.ustc.edu.cn/pypi/web/simple -r requirements.txt

export PYTHONPATH=`pwd`
export CONFIG_NAME=UNIT_TEST
python3.6 app/unit_tests/mock_broker.py &

pytest
```