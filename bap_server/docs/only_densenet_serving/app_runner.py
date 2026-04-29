#-*- coding:utf-8 -*-
import os
import numpy as np
from imp import reload
from PIL import Image, ImageOps
from flask import Flask, request, Response
import time
import logging
from keras.layers import Input
from keras.models import Model
import keras.backend as K
import keras
import tensorflow as tf
import keys
import densenet
import os,json
import shutil
import numpy as np
from glob import glob
image_files = glob('./test_images/*.*')


reload(densenet)

characters = keys.alphabet[:]
characters = characters[1:] + u'卍'
nclass = len(characters)

input = Input(shape=(32, None, 1), name='the_input')
y_pred= densenet.dense_cnn(input, nclass)
basemodel = Model(inputs=input, outputs=y_pred)
#modelPath = os.path.join(os.getcwd(), './models/weights_densenet.h5')
modelPath = os.getenv("MODEL_PATH", './models/weights_densenet.h5')
if os.path.exists(modelPath):
    basemodel.load_weights(modelPath)
global graph
graph = tf.get_default_graph()

def decode(pred):
    char_list = []
    pred_text = pred.argmax(axis=2)[0]
    for i in range(len(pred_text)):
        if pred_text[i] != nclass - 1 and ((not (i > 0 and pred_text[i] == pred_text[i - 1])) or (i > 1 and pred_text[i] == pred_text[i - 2])):
            char_list.append(characters[pred_text[i]])
    return u''.join(char_list)

def predict(img):

    width, height = img.size[0], img.size[1]
    scale = height * 1.0 / 32
    width = int(width / scale)

    img = img.resize([width, 32], Image.ANTIALIAS)
    img = np.array(img).astype(np.float32) / 255.0 - 0.5

    X = img.reshape([1, 32, width, 1])
    with graph.as_default():
        y_pred = basemodel.predict(X)
        y_pred = y_pred[:, :, :]
        out = decode(y_pred)

    return out


def densenet_ocr(image_file):
    image = np.array(Image.open(image_file).convert('RGB'))
    # image = image.resize((280, 32), Image.ANTIALIAS)
    image = Image.fromarray(image).convert('L')
    result = predict(image)
    print(result)
    return result


app = Flask(__name__)


@app.route('/hello')
def hello_world():
    return 'hello world'


def densenet_reasoning(image_path):
    result_dir = './test_result'
    text_info = []
    i = 0
    t = time.time()
    result = densenet_ocr(image_path)
    print("Mission complete, it took {:.3f}s".format(time.time() - t))
    print("\nRecognition Result:\n")
    text_info.append(result)
    return text_info


@app.route('/densenet', methods=['POST'])
def densenet():
    ## 解析request
    image_path = request.json['image_path']
    result_dir = './test_result'
    if os.path.exists(result_dir):
        shutil.rmtree(result_dir)
    os.mkdir(result_dir)

    text_info = densenet_reasoning(image_path)
    #keras.backend.clear_session()
    return Response(json.dumps(text_info), mimetype='application/json')


if __name__ == '__main__':
    app.run("0.0.0.0", port=8082)