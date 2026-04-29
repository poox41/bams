FROM daocloud.io/daocloud/dap_tensorflow:cpu-base
WORKDIR /code
# install tensorflow
ENV TF_VERSION=1.9
RUN pip install tensorflow==${TF_VERSION} -i https://mirrors.aliyun.com/pypi/simple/ && \
    pip3 install tensorflow==${TF_VERSION} -i https://mirrors.aliyun.com/pypi/simple/

# instlal chineses ocr env
RUN mkdir ~/.pip
ADD pip.conf ~/.pip/pip.conf
RUN apt-get update
RUN apt-get install -y python-qt4
COPY chinese_ocr /code/chinese_ocr
WORKDIR /code/chinese_ocr
RUN sh setup.sh
WORKDIR /code
RUN rm -rf /code/chinese_ocr