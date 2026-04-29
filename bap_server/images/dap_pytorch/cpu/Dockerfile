FROM daocloud.io/daocloud/dap_tensorflow:cpu-base
ENV PYTORCH_VERSION=1.0.0
ENV TORCH_VERSION=0.2.0
# python2.7 install prtorch
RUN pip install torch==${PYTORCH_VERSION} torchvision==${TORCH_VERSION} tensorboardX future -i https://mirrors.aliyun.com/pypi/simple/ && \
    pip3 install torch==${PYTORCH_VERSION} torchvision==${TORCH_VERSION} tensorboardX future -i https://mirrors.aliyun.com/pypi/simple/
