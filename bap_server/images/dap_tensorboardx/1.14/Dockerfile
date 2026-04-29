FROM python:2.7
RUN pip install tensorflow tensorboardX -i https://pypi.tuna.tsinghua.edu.cn/simple/
ENTRYPOINT ["tensorboard","--logdir"]
CMD ["/result"]