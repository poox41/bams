from .pytorch_svc import *
from .tf_svc import *
from app.utils.common import get_attr
from app.model_repo.models import AIFrameWorkTypeEnum


def create_model_repo_svc(svc_type, obj=None):
    """模型处理文件工厂函数

    Args:
        svc_type (_type_): ai框架类型
        obj (_type_, optional): _description_. Defaults to None.
    Raises:
        RuntimeError: 框架不存在
    """
    if svc_type == AIFrameWorkTypeEnum.PT:
        return PyTorchModelSVC(obj)
    elif svc_type == AIFrameWorkTypeEnum.TF:
        return TensorFlowModelSVC(obj)
    else:
        raise RuntimeError("not support this ai framework")
