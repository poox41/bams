#!/bin/bash
# 在Shell中，用括号来表示数组，数组元素用“空格”符号分割开。

file=(
'daocloud.io/daocloud/dap:develop-69f8bbd'
'daocloud.io/daocloud/dap-gpu-job-exporter'
)

if [ ! -d "image" ]; then
  mkdir image
fi
cd ./image

for((i=0;i<${#file[*]};i++));
do
echo ${file[i]}': saving...'
docker save ${file[i]} -o './'${file[i]//\//\_}'.tar'
echo ${file[i]}': finished.'
done

cd ..
tar -cvf image.tar ./image/*
rm -rf ./image

