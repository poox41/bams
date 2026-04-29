FROM daocloud.io/daocloud/dap_tensorflow:gpu-base
#  install mxnet
ENV MXNET_VERSION=1.4.1
RUN pip install mxnet-cu90==${MXNET_VERSION}  -i https://mirrors.aliyun.com/pypi/simple/ && \
    pip3 install mxnet-cu90==${MXNET_VERSION}  -i https://mirrors.aliyun.com/pypi/simple/
