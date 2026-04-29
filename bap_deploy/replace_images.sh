#!/bin/bash

if [ $# -ne 1 ]; then
  echo "用法: $0 镜像列表文件"
  exit 1
fi

IMAGE_LIST_FILE="$1"

if [ ! -f "$IMAGE_LIST_FILE" ]; then
  echo "镜像列表文件不存在: $IMAGE_LIST_FILE"
  exit 1
fi

# 读取镜像列表，构建镜像名与新镜像地址的映射
declare -A IMAGE_MAP
IMAGE_NAME=""

while read -r line; do
  # 跳过空行
  [[ -z "$line" ]] && continue
  # 解析镜像名
  if [[ "$line" =~ ^#\ (.*):$ ]]; then
    IMAGE_NAME="${BASH_REMATCH[1]}"
    continue
  fi
  # 解析镜像地址
  if [[ "$line" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+:[0-9]+/.*$ ]] && [[ -n "$IMAGE_NAME" ]]; then
    IMAGE_MAP["$IMAGE_NAME"]="$line"
    IMAGE_NAME=""
  fi
done < "$IMAGE_LIST_FILE"

# 查找 dap 和 prometheus 目录下的所有配置文件
find dap prometheus -type f \( -name "*.yaml" -o -name "*.yml" -o -name "*.json" -o -name "*.conf" \) | while read -r file; do
  for IMAGE_NAME in "${!IMAGE_MAP[@]}"; do
    # 判断文件名中是否包含镜像名
    if [[ "$file" == *"$IMAGE_NAME"* ]]; then
      # 替换 image 字段
      sed -i "s#\(image:\s*\).*#\1${IMAGE_MAP[$IMAGE_NAME]}#g" "$file"
      sed -i "s#\(image\":\s*\"\).*\"#\1${IMAGE_MAP[$IMAGE_NAME]}\"#g" "$file"
      echo "已处理 $file 替换镜像 $IMAGE_NAME"
    fi
  done
done

echo "镜像替换完成。"