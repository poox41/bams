FROM daocloud.io/daocloud/dap_pytorch_1.0.0:gpu
RUN  sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list && apt-get update && \
     apt-get install -y libgmp-dev libmpfr-dev libmpc-dev unixodbc-dev python-dev python3-dev \
     build-essential libssl-dev libffi-dev \
     libxml2-dev libxslt1-dev zlib1g-dev
RUN jupyter notebook --version
COPY requirements.txt  /requirements.txt
RUN cd / && apt-get install -y python3.6-dev && pip3 install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
RUN pip3 install  Bottleneck==1.2.1
RUN pip3 install   tornado==4.5.2 \
    traitlets==4.3.2 \
    typing==3.6.2 \
    unicodecsv==0.14.1 \
    urllib3==1.21.1 \
    wcwidth==0.1.7 \
    webencodings==0.5.1 \
    Werkzeug==0.12.2 \
    wrapt==1.10.11 \
    xgboost==0.81 \
    xlrd==1.1.0 \
    XlsxWriter==0.9.8 \
    xlwt==1.3.0 \
    zict==0.1.2   -i https://mirrors.aliyun.com/pypi/simple/
RUN pip3 install gmpy2==2.0.8 pyodbc==4.0.17 six==1.10.0  pycurl==7.43.0  numpy==1.17.0 bitarray==0.8.1 \
    fastcache==1.0.2  pycrypto==2.6.1 cytoolz==0.8.2 \
    pycosat==0.6.3  -i https://mirrors.aliyun.com/pypi/simple/
RUN jupyter notebook --version