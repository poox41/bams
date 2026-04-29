#!/bin/bash

if [ ! -f "image.tar" ]; then
  echo "image.tar does not exist."
else
  if [ ! -d "image" ]; then
    mkdir image
  fi
  tar -xvf image.tar ./image
fi

dir=./image
for file in $dir/*; do
  echo $file': loading...' 
  docker load -i $file
  echo $file': finished.'
done

rm -rf ./image

