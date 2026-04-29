FROM docker.io/tensorflow/tensorflow:2.7.1-gpu-jupyter
RUN echo "#!/usr/bin/env bash" >> /run_jupyter.sh && echo jupyter notebook \"\$\@\" >> /run_jupyter.sh
RUN chmod +x /run_jupyter.sh
RUN pip install jupyterlab -i https://pypi.tuna.tsinghua.edu.cn/simple
WORKDIR /workspace/code