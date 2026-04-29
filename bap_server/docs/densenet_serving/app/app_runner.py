# -*- coding:utf-8 -*-
from flask import Flask, request, Response
import json
import time
import logging
from PIL import Image
import numpy as np
import os
import shutil

app = Flask(__name__)


@app.route('/hello')
def hello_world():
    return 'hello world'


def densenet_reasoning(image_path):
    result_dir = './test_result'
    text_info = {}
    i = 0
    image = np.array(Image.open(image_path).convert('RGB'))
    t = time.time()
    import ocr
    result, image_framed = ocr.model(image)
    output_file = os.path.join(result_dir, image_path.split('/')[-1])
    Image.fromarray(image_framed).save(output_file)
    print("Mission complete, it took {:.3f}s".format(time.time() - t))
    print("\nRecognition Result:\n")
    for key in result:
        print(result[key][1])
        text_info[i] = result[key][1]
        i += 1
    return text_info


@app.route('/densenet', methods=['POST'])
def densenet():
    ## 解析request
    image_path = request.json['image_path']
    print image_path
    result_dir = './test_result'
    if os.path.exists(result_dir):
        shutil.rmtree(result_dir)
    os.mkdir(result_dir)

    text_info = densenet_reasoning(image_path)

    return Response(json.dumps(text_info), mimetype='application/json')


if __name__ == '__main__':
    app.run("0.0.0.0", port=8082, debug=True, use_reloader=False)
