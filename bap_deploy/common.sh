#!/bin/bash
# Harbor仓库地址
export HARBOR_HOST="http://153.35.82.15:31500"
# Harbor用户名
export HARBOR_USERNAME="admin"
# Harbor仓库密码
export HARBOR_PASSWORD="changeme"
kubectl create ns dap-system
kubectl create secret docker-registry harbor --docker-server=${HARBOR_HOST} --docker-password=${HARBOR_PASSWORD} --docker-username=${HARBOR_USERNAME} -ndap-system
