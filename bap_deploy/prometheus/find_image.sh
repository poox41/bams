#!/bin/bash
ls | grep $1 | while read line
do
   cat ${line} |grep image:
done
