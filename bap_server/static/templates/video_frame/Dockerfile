FROM daocloud.io/python:3.6

COPY . /app
ENV PYTHONPATH /app
WORKDIR /app

RUN python -m pip install --upgrade pip -i https://pypi.douban.com/simple
RUN pip install pyinstaller==3.6 setuptools==39.0.1 -i https://pypi.douban.com/simple
RUN pip install -i https://pypi.douban.com/simple -r requirements.txt


RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list
RUN sed -i 's/security.debian.org/mirrors.aliyun.com\/debian-security/g' /etc/apt/sources.list
RUN apt-get update && apt-get install -y imagemagick libgl1-mesa-glx
# RUN pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/

ENTRYPOINT ["python", "main.py"]
CMD ["--help"]
