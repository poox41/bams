import time

from typing import Optional
from fastapi import File, Form, Header, UploadFile
from app.utils.common import parse
from app.utils.dap_server import get_predict_server_info

from app.utils.triton import start_triton_predict


async def yolov5_predictor_view(
    space_id: str,
    server_id: str,
    file: UploadFile = File(...),
    authorization: Optional[str] = Header(None),
    authorizationSpace: Optional[str] = Header(None),
    authorizationType: Optional[str] = Header(None),
):
    depends = await get_predict_server_info(space_id, server_id, authorization, authorizationSpace, authorizationType)
    from app.handler.yolov5_handler import Predictor

    content = await file.read()
    predictor = Predictor(depends)
    data = predictor.preprocess(content)
    triton_data = {
        "id": "1",
        "inputs": [
            {
                "name": predictor.metadata["setting"]["input"][0]["name"],
                "datatype": predictor.metadata["setting"]["input"][0]["data_type"],
                "shape": predictor.input_shape,
                "data": data,
            }
        ],
        "outputs": [
            {
                "name": predictor.metadata["setting"]["output"][0]["name"],
            }
        ],
    }

    res = await start_triton_predict(depends["ns"], depends["service"], triton_data)
    prediction = parse(res["outputs"][0])
    pre_data = []
    labels = depends["labels"]
    for i in predictor.postprocess(prediction):
        pre_data.append(
            {
                "x1": i[0],
                "y1": i[1],
                "x2": i[2],
                "y2": i[3],
                "conf": i[4],
                # 找到标签映射，没找到则返回该数字
                "tag": labels[int(i[5])] if len(labels) > int(i[5]) else str(i[5]),
            }
        )
    return pre_data


async def img_classification_predictor_view(
    space_id: str,
    server_id: str,
    file: UploadFile = File(...),
    authorization: Optional[str] = Header(None),
    authorizationSpace: Optional[str] = Header(None),
    authorizationType: Optional[str] = Header(None),
):
    depends = await get_predict_server_info(space_id, server_id, authorization, authorizationSpace, authorizationType)
    from app.handler.img_classfication import Predictor

    content = file.file.read()
    predictor = Predictor(depends)
    data = predictor.preprocess(content)
    triton_data = {
        "id": "1",
        "inputs": [
            {
                "name": predictor.metadata["setting"]["input"][0]["name"],
                "datatype": predictor.metadata["setting"]["input"][0]["data_type"],
                "shape": predictor.input_shape,
                "data": data.tolist(),
            }
        ],
        "outputs": [
            {
                "name": predictor.metadata["setting"]["output"][0]["name"],
                "parameters": {"classification": len(depends.get("labels", "")) or 5},
            }
        ],
    }
    res = await start_triton_predict(depends["ns"], depends["service"], triton_data)
    prediction = parse(res["outputs"][0])
    pre_data = []
    for i in predictor.postprocess(prediction):
        pre_data.append(i)
    return pre_data
