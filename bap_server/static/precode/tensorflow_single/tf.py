#!/usr/bin/env python
# -*- coding: utf-8 -*-
from tensorflow.examples.tutorials.mnist import input_data
import tensorflow as tf
from tensorflow.python.saved_model import tag_constants
from tensorflow.python.saved_model.signature_def_utils_impl import predict_signature_def
import os
flags = tf.app.flags
flags.DEFINE_string('dataset_dir', os.getenv('DATASET_DIR', '/dataset/demo_dataset'),
                    'Directory  for storing mnist data')
flags.DEFINE_string('result_dir', os.getenv('RESULT_DIR', '/result/saved_model'), 'Directory  for storing log data')


FLAGS = flags.FLAGS



mnist = input_data.read_data_sets(FLAGS.dataset_dir, one_hot=True)

# 设置使用GPU
config = tf.ConfigProto()
gpu_options = tf.GPUOptions(per_process_gpu_memory_fraction=1.0)
config.gpu_options.allow_growth = False
sess = tf.InteractiveSession(config=config)

print(mnist.train.images.shape, mnist.train.labels.shape)
print(mnist.test.images.shape, mnist.test.labels.shape)
print(mnist.validation.images.shape, mnist.validation.labels.shape)

# sess = tf.InteractiveSession()
x = tf.placeholder(tf.float32, [None, 784], name="myInput")
W = tf.Variable(tf.zeros([784, 10]))
b = tf.Variable(tf.zeros([10]))

y = tf.nn.softmax(tf.matmul(x, W) + b)
y_ = tf.placeholder(tf.float32, [None, 10])
cross_entropy = tf.reduce_mean(-tf.reduce_sum(y_ * tf.log(y), 1))

tf.identity(y, name="myOutput")

train_step = tf.train.GradientDescentOptimizer(0.5).minimize(cross_entropy)
tf.global_variables_initializer().run()

for i in range(10000):
    batch_xs, batch_ys = mnist.train.next_batch(100)
    train_step.run({x: batch_xs, y_: batch_ys})
    if(i%1000 == 0):
        print("step",i)

print("train done")

correct_prediction = tf.equal(tf.argmax(y, 1), tf.argmax(y_, 1))
accuracy = tf.reduce_mean(tf.cast(correct_prediction, tf.float32))

print("acc",accuracy.eval({x: mnist.test.images, y_: mnist.test.labels}))

# tf.saved_model.simple_save(sess,
#             "./model",
#             inputs={"myInput": x},
#             outputs={"myOutput": y})

builder = tf.saved_model.builder.SavedModelBuilder(FLAGS.result_dir)

signature = predict_signature_def(inputs={'myInput': x},
                                  outputs={'myOutput': y})
builder.add_meta_graph_and_variables(sess=sess,
                                     tags=[tag_constants.SERVING],
                                     signature_def_map={'predict': signature})
builder.save()
