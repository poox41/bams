
from typing import List, Optional
from core.schema import BaseSchema
from pydantic.fields import Field


class Yolov5PredictorRes(BaseSchema):
    x1: str = Field(description="左上点x")
    y1: str = Field(description="左上点y")
    x2: str = Field(description="右下点x")
    y2: str = Field(description="右下点y")
    conf: float = Field(description="置信度")
    tag: str = Field(description="标签")

class PredictorCreateReq(BaseSchema):
    name: Optional[str] = Field(description="名称")
    description: Optional[str] = Field(description="描述")
    
class ImgClassficationPredictorRes(BaseSchema):
    conf: float = Field(description="置信度")
    tag: str = Field(description="标签")

