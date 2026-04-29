FROM daocloud.io/atsctoo/golang:1.16 AS builder 

# ENV 设置环境变量
ENV GOPATH=/opt/repo
ENV GO111MODULE=on
ENV GOPROXY=https://goproxy.io,direct

# COPY 源路径 目标路径
COPY . /src/github.com/daocloud/dap-gateway

# RUN 执行 go build .
RUN cd /src/github.com/daocloud/dap-gateway && go build cmd/main.go

FROM daocloud.io/library/nginx:1.17.0

RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list
RUN apt-get update && apt-get install -y bash curl zip unzip htop


RUN apt-get install -y locales && \
    sed -ie 's/# zh_CN.UTF-8 UTF-8/zh_CN.UTF-8 UTF-8/g' /etc/locale.gen && \
    locale-gen && rm -rf /var/lib/apt/lists/*
ENV LANG zh_CN.UTF-8

# COPY 源路径 目标路径 从镜像中 COPY
COPY --from=builder /src/github.com/daocloud/dap-gateway/main /opt 

# EXPOSE 设置端口映射
EXPOSE 8001/tcp

# WORKDIR 设置工作目录
WORKDIR /opt

# CMD 设置启动命令
CMD ["/bin/bash", "-c", "nginx;./main -env pro"]
    