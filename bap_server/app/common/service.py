from app.common.models import GpuTypeModel
from app.storage.database import sqlalchemy_session


def list_gpu_type(space_id):
    with sqlalchemy_session() as session:
        gpu_types = session.query(GpuTypeModel).all()
        return gpu_types


def init_gpu_type_default():
    with sqlalchemy_session() as session:
        gpu_types = session.query(GpuTypeModel).all()
        if not gpu_types:
            nvidia = GpuTypeModel(name="nvidia",
                                  value="nvidia.com/gpu",
                                  description="nvidia")
            share = GpuTypeModel(name="share",
                                 value="aliyun.com/gpu-mem",
                                 description="share")
            session.add(nvidia)
            session.add(share)
            session.flush()
