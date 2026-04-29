import json
import logging
import aiohttp
from core.config.common import config
from core.i18n import gettext

from core.utils.api_exception import BadRequestException, NotFoundException
from core.utils.tracer import async_collect_duration


@async_collect_duration
async def get_predict_server_info(space_id: str, server_id: str, token: str, auth_space: str, token_type: str):
    """获取推理服务需要的依赖数据

    Args:
        space_id (str): 项目组id
        server_id (str): 推理服务id
        token (str): token
        token_type (str): token类型
        auth_space (str): 认证项目组

    Returns:
        data: {
            "ns": xxx k8 namespace
            "service": xxx k8 service name
            "labels": ["xxx", "xxx"] 标签信息
            "input_shape": [1, 3, 640, 640] 输入图片大小
        }
    """
    if not auth_space:
        auth_space = space_id

    # 从dap-server服务获取模型推理服务的依赖
    host = f"http://{config.DAP_SERVER_HOST}/v1/spaces/{space_id}/predict_server/{server_id}/depends/v2"

    headers = {"Authorization": token, "AuthorizationSpace": auth_space}
    if token_type:
        headers["AuthorizationType"] = token_type

    async with aiohttp.ClientSession(headers=headers) as session:
        try:
            async with session.get(host) as response:
                res = await response.text()
                data = json.loads(res)
                if response.status == 200:
                    return data["data"]
                else:
                    raise BadRequestException(data["error_info"])
        except Exception as e:
            logging.error("get predict server depends failed" + f" {str(e)}")
            raise BadRequestException(str(e))
