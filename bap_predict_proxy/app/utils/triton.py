import json
import logging
import aiohttp
import time

from core.i18n import gettext
from typing import Any, Dict, List, Optional
from core.schema import BaseSchema
from pydantic.fields import Field

from core.utils.api_exception import BadRequestException, NotFoundException
from core.utils.tracer import async_collect_duration


class TritonInput(BaseSchema):
    name: str = Field(description="参数名称", default="INPUT__0")
    datatype: str = Field(description="数据类型", default="FP32")
    shape: List[int] = Field(description="推理对象(tensor)的尺寸", default=[1, 3, 224, 224])
    data: List[Any] = Field(description="推理对象(tensor)转json数组")


class TritonOutput(BaseSchema):
    name: str = Field(description="输出参数名称", default="INPUT__0")
    parameters: Optional[Dict] = Field(description="扩展参数")


class TritonRes(BaseSchema):
    id: int = Field(description="id")
    inputs: List[TritonInput] = Field(description="名称")
    outputs: List[TritonOutput] = Field(description="名称")
    description: Optional[str] = Field(description="描述")


@async_collect_duration
async def start_triton_predict(ns: str, service: str, data: TritonRes):
    host = f"http://{service}.{ns}.svc.cluster.local:8000"
    # host = f"http://10.70.12.11:31222"
    # host = f"http://10.70.120.5:38449/predict_prod_146de00b-a016-4562-9308-968982268736"
    triton_url = f"{host}/v2/models/models/versions/1/infer"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(triton_url, json=data) as response:
                res = await response.text()
                if response.status == 200:
                    return json.loads(res)
        except Exception as e:
            logging.error(f"predict request failed {triton_url} {str(e)}")
            raise BadRequestException(gettext("predict request failed "))
        else:
            logging.error(gettext("predict failed") + f" {response.status} {res}")
            raise BadRequestException(gettext("predict failed") + f" {response.status} {res}")
