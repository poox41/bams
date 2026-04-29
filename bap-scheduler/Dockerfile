FROM daocloud.io/atsctoo/golang:1.18 AS builder

WORKDIR /root/
ENV GO111MODULE=on
ENV GOPROXY=https://goproxy.io,direct
COPY ./ .
RUN  cmd/swag-linux/swag init -g cmd/main.go --exclude=internal/pkg && go build cmd/main.go

FROM daocloud.io/atsctoo/ubuntu:20.04

ENV TZ=Asia/Shanghai

RUN apt update && apt install -y locales && \
    sed -ie 's/# zh_CN.UTF-8 UTF-8/zh_CN.UTF-8 UTF-8/g' /etc/locale.gen && \
    locale-gen && rm -rf /var/lib/apt/lists/*
ENV LANG zh_CN.UTF-8

COPY --from=builder /root/main /app/
COPY --from=builder /usr/share/zoneinfo /usr/share/zoneinfo

WORKDIR /app/

CMD ["/bin/bash", "-c", "./main -env pro"]
