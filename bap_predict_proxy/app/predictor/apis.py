from typing import List
from fastapi import APIRouter

from core.dependencies import base_dependen
from app.predictor.views import img_classification_predictor_view, yolov5_predictor_view
from app.predictor.schema import ImgClassficationPredictorRes, Yolov5PredictorRes


router = APIRouter(prefix="/predict_proxy/predictor", tags=["predictor project"])

router.add_api_route(
    name="yolov5图像检测推理接口",
    path="/yolov5/spaces/{space_id}/server/{server_id}/infer",
    endpoint=yolov5_predictor_view,
    methods=["POST"],
    response_model=List[Yolov5PredictorRes],
    dependencies=[base_dependen],
)

router.add_api_route(
    name="图像分类推理接口",
    path="/img_classfication/spaces/{space_id}/server/{server_id}/infer",
    endpoint=img_classification_predictor_view,
    methods=["POST"],
    response_model=List[ImgClassficationPredictorRes],
    dependencies=[base_dependen],
)
