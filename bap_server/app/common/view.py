from app.common.schema import GpuTypeSchema
from app.common.service import list_gpu_type


def list_gpu_type_view(space_id):
    gpu_types = list_gpu_type(space_id)
    return GpuTypeSchema(many=True).dump(gpu_types).data, 200
