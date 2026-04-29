FROM daocloud.io/daocloud/dap_tensorflow:latest-gpu
RUN pip install jupyterlab
ADD sources.list /etc/apt/
RUN mkdir ~/.pip
ADD pip.conf ~/.pip/pip.conf
RUN apt-get update
RUN apt-get install -y python-qt4
COPY chinese_ocr /code/chinese_ocr
WORKDIR /code/chinese_ocr
RUN sh setup.sh
WORKDIR /code
RUN rm -rf /code/chinese_ocr