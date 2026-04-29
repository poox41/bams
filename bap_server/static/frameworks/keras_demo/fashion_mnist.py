#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 2018/12/17 9:41 PM
"""
import tensorflow as tf
from tensorflow import keras
import numpy as np
import os
flags = tf.app.flags
# 定义数据路径
flags.DEFINE_string('dataset_dir', os.getenv('DATASET_DIR', '~/.keras/datasets'), 'Directory  for storing mnist data')
flags.DEFINE_string('result_dir', os.getenv('RESULT_DIR', './result'), 'Directory  for storing log data')

# 训练参数
flags.DEFINE_integer('epochs', os.getenv('EPOCHS', 10000), 'Number of training steps to perform')
flags.DEFINE_integer('batch_size', os.getenv('BATCH_SIZE', 100), 'Training batch size ')
flags.DEFINE_float('learning_rate', os.getenv('LEARNING_RATE', 0.001), 'Learning rate')

# TODO
flags.DEFINE_float('save_checkpoint_steps', os.getenv('SAVE_CHECKPOINT_STEPS', None),
                   'in number of global steps, that a checkpoint is saved using a default checkpoint saver')
flags.DEFINE_float('save_checkpoint_secs', os.getenv('SAVE_CHECKPOINT_SECS', 10),
                   'in seconds, that a checkpoint is saved using a default checkpoint saver')

# TODO 分布式

FLAGS = flags.FLAGS

def dataset():
    fashion_mnist = keras.datasets.fashion_mnist
    '''
    train_images 和 train_labels 数组是训练集，即模型用于学习的数据。
    测试集 test_images 和 test_labels 数组用于测试模型。
    '''
    (train_images, train_labels), (test_images, test_labels) = fashion_mnist.load_data()
    class_names = ['T-shirt/top', 'Trouser', 'Pullover', 'Dress', 'Coat',
                   'Sandal', 'Shirt', 'Sneaker', 'Bag', 'Ankle boot']
    train_images = train_images / 255.0
    test_images = test_images / 255.0
    return (train_images, train_labels), (test_images, test_labels)


def create_model():
    return keras.Sequential([
        keras.layers.Flatten(input_shape=(28, 28)),
        keras.layers.Dense(128, activation=tf.nn.relu),
        keras.layers.Dense(10, activation=tf.nn.softmax)
    ])


def train():
    (train_images, train_labels), (test_images, test_labels) = dataset()
    model = create_model()
    model.compile(
        optimizer=keras.optimizers.Adam(lr=FLAGS.learning_rate, beta_1=0.9, beta_2=0.999, epsilon=None, decay=0.0, amsgrad=False),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy'])

    callbacks = [
        # Interrupt training if `val_loss` stops improving for over 2 epochs
        tf.keras.callbacks.EarlyStopping(patience=2, monitor='val_loss'),
        # Write TensorBoard logs to `./logs` directory
        tf.keras.callbacks.TensorBoard(log_dir=FLAGS.result_dir)
    ]
    # model.fit(train_images, train_labels, epochs=5)
    model.fit(train_images, train_labels, batch_size=FLAGS.batch_size, epochs=FLAGS.epochs, callbacks=callbacks,
              validation_data=(test_images, test_labels))

    # Save entire model to a HDF5 file
    model.save('fashion_mnist.h5')


def evaluate_and_predict():
    (_, _), (test_images, test_labels) = dataset()
    class_names = ['T-shirt/top', 'Trouser', 'Pullover', 'Dress', 'Coat',
                   'Sandal', 'Shirt', 'Sneaker', 'Bag', 'Ankle boot']
    # Recreate the exact same model, including weights and optimizer.
    model = tf.keras.models.load_model('fashion_mnist.h5')
    model.summary()

    # test_loss, test_acc = model.evaluate(test_images, test_labels)
    # print("test predict",test_loss,test_acc)

    y_pred = model.predict(test_images[0:1])
    print('predict: {}:{} result {} '.format(class_names[test_labels[0]], test_labels[0], np.argmax(y_pred[0])))


if __name__ == '__main__':
    #train()
    evaluate_and_predict()
    pass
