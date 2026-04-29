from datetime import datetime
import json
import logging
import os
import time
from kubernetes.client.models.v1_job_status import V1JobStatus
from kubernetes.client.models.v1_pod import V1Pod
from kubernetes.client.models.v1_pod_list import V1PodList
from kubernetes.client.models.v1_pod_status import V1PodStatus
import pystache

from flask_babel import lazy_gettext as gettext
from sqlalchemy.sql.expression import or_
from app.config.common import config
from app.k8s_client.k8s_client import create_from_yaml, delete_from_yaml, get_pod_by_label
from app.model_repo.models import CompressTaskStatus, ModelCompressVersionModel
from app.ai_frameworks.models import Frameworks
from app.schedule.models import JobModel, JobTypeEnum
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import BadRequestException, NotFoundException
from app.back_task.task_pool import task_pool


LOG = logging.getLogger(__name__)

NoneCheck = ["", None, "0", 0]


def get_framwork_by_name(name, gpu_num):
    """通过框架名和gpu数获取镜像

    Args:
        name ([type]): 框架名
        gpu_num ([type]): gpu个数，0 "0" "None" "" 代表不使用gpu

    Raises:
        BadRequestException: 找不到记录

    Returns:
        image: 镜像
    """
    with sqlalchemy_session() as session:
        q = session.query(Frameworks).filter(Frameworks.name == name).first()
        if not q:
            raise BadRequestException(gettext("framework {} not found").format(name))
        image = q.parameter["cpu_image"] if gpu_num in NoneCheck else q.parameter["image"]
    return image


def check_compress_algorithm(ai_algorithm):
    """检查压缩算法是否存在"""
    if not os.path.join(config.COMPRESS_TOOL_DIR, ai_algorithm):
        raise BadRequestException(gettext("get compress algorithm workspace {} failed").format(ai_algorithm))


def create_compress_job(namespace: str, compressVer: ModelCompressVersionModel, dataset_path):
    """创建压缩任务

    Args:
        namespace (str): Namespace
        compressVer (ModelCompressVersionModel):
        dataset_path (str):
    """

    job_file = os.path.join(config.COMPRESS_TOOL_DIR, compressVer.ai_algorithm, "config", "job.yaml")
    with open(job_file) as f:
        ps_tempplate_yaml = f.read()

    if compressVer.resource.get("gpu"):
        resource_gpu = "nvidia.com/gpu" + ": " + compressVer.resource.get("gpu")
    else:
        resource_gpu = ""

    image = get_framwork_by_name(compressVer.ai_framework, compressVer.resource.get("gpu"))

    data = {
        "REQUEST_CPU": compressVer.resource.get("cpu"),
        "REQUEST_MEMORY": compressVer.resource.get("memory") + "Gi",
        "RESOURCE_GPU": resource_gpu,
        "NAMESPACE": namespace,
        "APP_ID": "{}-{}".format("compress", compressVer.id),
        "JOB_ID": "dap-{}-job".format(compressVer.id),
        "IMAGE": image,
        "LIMIT_CPU": compressVer.resource.get("cpu"),
        "LIMIT_MEMORY": compressVer.resource.get("memory") + "Gi",
        "HOST_CODE_DIR": compressVer.code_path,
        "HOST_MODEL_DIR": compressVer.model_path,
        "HOST_RESULT_DIR": compressVer.result_path,
        "HOST_DATASET_DIR": dataset_path,
        "MOUNT_DATASET_DIR": "/dataset/" + os.path.basename(dataset_path),
    }
    resource_yamls = pystache.render(ps_tempplate_yaml, data)
    with sqlalchemy_session() as session:
        job = JobModel(training_id=compressVer.id, resource_yamls=resource_yamls, job_type=JobTypeEnum.Compress)
        session.add(job)
        # TODO fixme add result
        results = create_from_yaml(resource_yamls)
    return results


def delete_compress_job(namespace: str, compressVer: ModelCompressVersionModel):
    """删除压缩任务

    Args:
        namespace (str): [description]
        compressVer (ModelCompressVersionModel): [description]
    """
    # 从job表中获取yaml
    with sqlalchemy_session() as session:
        job_yaml = (
            session.query(JobModel)
            .filter(JobModel.job_type == JobTypeEnum.Compress, JobModel.training_id == compressVer.id)
            .first()
        )
        if not job_yaml:
            return
    try:
        delete_from_yaml(job_yaml.resource_yamls)
    except Exception as e:
        # 不存在的pod不做删除
        if "not found" in str(e):
            return
        else:
            raise e


def delete_compress_result_path(ver: ModelCompressVersionModel):
    """删除压缩任务的结果路径

    Args:
        ver (ModelCompressVersionModel): [description]
    """
    if os.path.exists(ver.result_path):
        file_storage.delete(ver.result_path)
        os.makedirs(ver.result_path)


def list_job_pod(namespace, job_id):
    """通过job获取pod

    Args:
        namespace (str): namespace
        job_id (str): 记录id

    Returns:
        pods: 所有pod
    """
    return get_pod_by_label("dap_job_id", "dap-{}-job".format(job_id), namespace)


def get_result_json_file(result_path):
    """获取压缩任务的结果

    Args:
        result_path (结果文件地址): nfs path
    """
    try:
        with open(os.path.join(result_path, "result.json"), "r") as f:
            return json.load(f)
    except Exception as e:
        LOG.exception(e)
        return None


def sync_compress_to_mysql_task(compressVer: ModelCompressVersionModel):
    """同步压缩任务到数据库

    Args:
        compressVer (ModelCompressVersionModel): 模型压缩任务
    """
    # 在另一个线程中需要重新查询以保证当前线程session中拥有该orm对象
    try:
        pods: V1PodList = list_job_pod(compressVer.namespace, compressVer.id)
        # 停止状态则检查关联的pod是否已经退出
        if compressVer.status == CompressTaskStatus.Stopping:
            if pods:
                compressVer.status = CompressTaskStatus.Stopping
            else:
                compressVer.status = CompressTaskStatus.Ready
            return

        # 如果不存在pod，且原状态为创建则无需变更状态代表pod还在调度中;否则代表任务状态异常
        if not pods:
            compressVer.status = (
                CompressTaskStatus.Creating
                if compressVer.status == CompressTaskStatus.Creating
                else CompressTaskStatus.UnKnow
            )
            return

        # 理论上不会有多个pod，但job控制器是可以生成多个pod的，我们取最后一个pod
        lastPod: V1Pod = pods[0]
        pod_status = lastPod.status.phase
        if pod_status == "Pending":
            compressVer.status = CompressTaskStatus.Pending
        elif pod_status == "Failed":
            compressVer.status = CompressTaskStatus.Failed
        elif pod_status == "Succeeded":
            # 获取result.json文件
            res = get_result_json_file(compressVer.result_path)
            if not res:
                compressVer.status = CompressTaskStatus.Completed
            else:
                compressVer.status = CompressTaskStatus.Success
                compressVer.model_precision = res.get("precision")
                compressVer.model_compression = res.get("compression")
                compressVer.model_accuracy = res.get("accuracy")
        elif pod_status == "Running":
            compressVer.status = CompressTaskStatus.Running
        else:
            compressVer.status = CompressTaskStatus.UnKnow
    except Exception as e:
        LOG.error(e)


def sync_compress_to_mysql(compressVerId):
    """同步压缩任务到数据库

    Args:
        compressVerId (str): 模型压缩任务id
    """
    # 在另一个线程中需要重新查询以保证当前线程session中拥有该orm对象
    with sqlalchemy_session() as session:
        compressVer = (
            session.query(ModelCompressVersionModel).filter(ModelCompressVersionModel.id == compressVerId).first()
        )
    sync_compress_to_mysql_task(compressVer)
    with sqlalchemy_session() as session:
        compressVer.end_time = datetime.now().astimezone()
        session.add(compressVer)
        session.flush()


def sync_compress_daemon():
    while True:
        try:
            LOG.info("---------start sync compress daemon--------")
            with sqlalchemy_session() as session:
                compressVerList = (
                    session.query(ModelCompressVersionModel)
                    .filter(
                        or_(
                            ModelCompressVersionModel.status == CompressTaskStatus.Running,
                            ModelCompressVersionModel.status == CompressTaskStatus.Pending,
                            ModelCompressVersionModel.status == CompressTaskStatus.Creating,
                            ModelCompressVersionModel.status == CompressTaskStatus.Insufficient,
                            ModelCompressVersionModel.status == CompressTaskStatus.Stopping,
                        )
                    )
                    .order_by(ModelCompressVersionModel.created_at.desc())
                    .all()
                )
            for comressVer in compressVerList:
                task_pool.submit(sync_compress_to_mysql, comressVer.id)
            time.sleep(config.TRAIN_SYNC_INTERVAL)
        except Exception as e:
            LOG.exception(e)
