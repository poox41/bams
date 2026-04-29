#!/bin/bash
PS=${PS-"192.168.1.240:22220"}
WORK=${WORK-"192.168.1.240:22221,192.168.1.248:22222"}
start(){
   local job_name=$1
   local task_index=$2
   local port=$3
   local gpu=" -e NVIDIA_VISIBLE_DEVICES=${4-none} "
   run="docker run -d --shm-size=2g --ulimit memlock=-1 --ulimit stack=67108864  -v `pwd`/dataset/:/dataset -v `pwd`/result:/result -v `pwd`/:/code/"
   run_2=" $gpu nvcr.io/nvidia/tensorflow:18.11-py3 python /code/tf.py --ps_hosts $PS --worker_hosts=$WORK "
   docker rm -f ${job_name}_${task_index}
   $run -p $port:$port --name ${job_name}_${task_index} $run_2 --job_name=${job_name} --task_index=${task_index}
   docker logs -f ${job_name}_${task_index}
}
start $@
#start ps 0 22220 none
#start worker 0 22221 none
#docker logs -f ps_0 none