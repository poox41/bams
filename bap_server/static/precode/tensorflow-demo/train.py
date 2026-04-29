import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.models import Sequential

import logging
import sys
gpus = tf.config.list_physical_devices("GPU")
if gpus:
    gpu0 = gpus[0]  # 如果有多个GPU，仅使用第0个GPU
    tf.config.experimental.set_memory_growth(gpu0, True)  # 设置GPU显存用量按需使用

logging.basicConfig(stream=sys.stdout)
logging.getLogger().setLevel(logging.INFO)

data_dir = "/workspace/dataset"
batch_size = 32

# VGG只支持224长宽图片
img_height = 224
img_width = 224


train_ds = tf.keras.utils.image_dataset_from_directory(
    data_dir, seed=123, image_size=(img_height, img_width), batch_size=batch_size
)

# 2.网络搭建
network = Sequential(
    [
        # 第一层
        layers.Conv2D(64, kernel_size=3, strides=1, padding="same", activation="relu"),
        layers.MaxPooling2D(pool_size=2, strides=2),
        # 第二层
        layers.Conv2D(128, kernel_size=3, strides=1, padding="same", activation="relu"),
        layers.MaxPooling2D(pool_size=2, strides=2),
        # 第三层
        layers.Conv2D(256, kernel_size=3, strides=1, padding="same", activation="relu"),
        # 第四层
        layers.Conv2D(256, kernel_size=3, strides=1, padding="same", activation="relu"),
        layers.MaxPooling2D(pool_size=2, strides=2),
        # 第五层
        layers.Conv2D(512, kernel_size=3, strides=1, padding="same", activation="relu"),
        # 第六层
        layers.Conv2D(512, kernel_size=3, strides=1, padding="same", activation="relu"),
        layers.MaxPooling2D(pool_size=2, strides=2),
        # 第七层
        layers.Conv2D(512, kernel_size=3, strides=1, padding="same", activation="relu"),
        # 第八层
        layers.Conv2D(512, kernel_size=3, strides=1, padding="same", activation="relu"),
        layers.MaxPooling2D(pool_size=2, strides=2),
        layers.Flatten(),  # 拉直 7*7*512
        # 第九层
        layers.Dense(1024, activation="relu"),
        layers.Dropout(rate=0.5),
        # 第十层
        layers.Dense(128, activation="relu"),
        layers.Dropout(rate=0.5),
        # 第十一层
        layers.Dense(5, activation="softmax"),
    ]
)
network.build(input_shape=(None, 224, 224, 3))  # 设置输入格式
network.summary()  # 打印各层参数表
network.compile(
    optimizer="adam", loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True), metrics=["accuracy"]
)

logging.info("start training")
# 3.模型训练（计算梯度，迭代更新网络参数）
epochs = 10
history = network.fit(train_ds, epochs=epochs)

network.save("/workspace/result/savedmodel")
