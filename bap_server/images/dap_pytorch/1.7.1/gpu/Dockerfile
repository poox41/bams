FROM docker.io/tensorflow/tensorflow:2.3.2-gpu-jupyter
RUN echo "#!/usr/bin/env bash" >> /run_jupyter.sh && echo jupyter notebook \"\$\@\" >> /run_jupyter.sh
RUN chmod +x /run_jupyter.sh
RUN pip install jupyterlab -i https://pypi.tuna.tsinghua.edu.cn/simple
RUN apt-get install -y python3-pip
RUN python3 -m pip install ipykernel && \
    python3 -m ipykernel install --user
COPY requirements.txt  /requirements.txt
RUN pip3 install -r /requirements.txt -i https://pypi.douban.com/simple
RUN rm -rf /root/.cache/pip
WORKDIR /code