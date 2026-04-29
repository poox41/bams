FROM daocloud.io/daocloud/dap_tensorflow_1.8:cpu

RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list
# 中文编码
RUN apt-get update && apt-get -y install vim apt-utils locales && \
    sed -ie 's/# zh_CN.UTF-8 UTF-8/zh_CN.UTF-8 UTF-8/g' /etc/locale.gen && \
    locale-gen
ENV LANG zh_CN.UTF-8
ENV PYTHONIOENCODING='utf_8'

RUN pip install flask -i https://mirrors.aliyun.com/pypi/simple/



# 设置上海时区
ENV TZ=Asia/Shanghai
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo '$TZ' > /etc/timezone

COPY app /app
WORKDIR /app
ENV PYTHONPATH /app

CMD ["python", "app_runner.py"]
