FROM tensorflow/tensorflow:2.8.0-jupyter  
RUN echo "#!/usr/bin/env bash" >> /run_jupyter.sh && echo jupyter notebook \"\$\@\" >> /run_jupyter.sh && chmod +x /run_jupyter.sh && \
    apt update && apt-get install sudo && sudo apt install -y libgl1-mesa-glx
COPY requirements.txt  /root/requirements.txt
COPY ./Arial.ttf  /root/.config/Ultralytics/
RUN pip3 install scipy -i https://pypi.douban.com/simple
RUN pip3 install -r /root/requirements.txt -i https://pypi.douban.com/simple
RUN rm -rf /root/*.txt /root/.cache /root/requirements.txt
WORKDIR /code
