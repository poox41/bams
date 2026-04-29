FROM python:2.7
RUN pip install tensorflow -i https://pypi.tuna.tsinghua.edu.cn/simple/
COPY ./tensorboard /tensorboard
WORKDIR /tensorboard
ENTRYPOINT ["/tensorboard/tensorboard","--logdir"]
CMD ["/result"]