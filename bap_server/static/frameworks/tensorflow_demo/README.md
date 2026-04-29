# Tensorflow

## run
1.debug
```
#ps
python tensorflow_mnist.py --dataset_dir=`pwd`/dataset --result_dir=`pwd`/result  --job_name=ps
#worker 0
python tensorflow_mnist.py --dataset_dir=`pwd`/dataset --result_dir=`pwd`/result
```
2. docker run
```
export PS=192.168.1.240:22220;export WORK=192.168.1.240:22221; ./start.sh  ps 0 22220
export PS=192.168.1.240:22220;export WORK=192.168.1.240:22221; ./start.sh  worker 0 22221

```


## 镜像 https://hub.docker.com/r/tensorflow/tensorflow
```
docker run -it -p 8888:8888 tensorflow/tensorflow
# nvidia gpu
docker run --runtime=nvidia -it -p 8888:8888 tensorflow/tensorflow:latest-gpu
```

*. 分布式运行： 参考：https://zhuanlan.zhihu.com/p/35083779  ok
*. 参数化数据集目录，结果目录：ok
*. docker run 测试：（见: start_tf.sh） ok
*. 训练参数: (train_steps,learning_rate,batch_size)  ok
*. 分布式参数: (ps_hosts,worker_hosts,job_name,task_index,issync)  如何根据用户指定数量进行变化？ ok
*. 如何保存状态: 设置 save_checkpoint_steps,save_checkpoint_secs，默认10步保存一次状态 ok
*. 是否可以基于上一次的结果运行:  （如果结果目录没有清空，就可以做继续）ok
*. GPU 测试:
    每个任务用一个GPU测试通过，ok
    每个任务多个GPU，和多GPU基本一样，需要同步变量，因此，没必要给一个worker多个GPU，增加复杂度. 参考： https://cloud.tencent.com/developer/news/203596

*. 优化脚本：结构化，算法模型单独为一个文件，方便用户修改  基本ok
*. 残差网络预置:
*. GoogleNet网络预置:

*. 是否可以单机运行（根据目前了解情况，数据量不是很大的情况下，单机性能更好：减少了数据传递时间）:
*. k8s yaml 如何增加`--shm-size=2g --ulimit memlock=-1 --ulimit stack=67108864` 参数:
*. 大量数据1TB的情况下，训练数据集的传输是否会成为瓶颈，如果架构？：
*. 如何发布: 发布结果目录


# 算法
## 卷积神经网络: 一种通用的特征提取与模式识别工具 (http://www.xml-data.org/JSJYY/2016-9-2508.htm)
卷积神经网络发展: LeNet -> AlexNet -> GoogLeNet -> ResNet -> DenseNet
应用： 图像分类/识别

## 递归神经网络: https://nndl.github.io/chap-%E5%BE%AA%E7%8E%AF%E7%A5%9E%E7%BB%8F%E7%BD%91%E7%BB%9C.pdf
BPTT -> LSTM
应用：语音识别、机器翻译、语音模型以及文本生成

学习链接：
 https://nndl.github.io/