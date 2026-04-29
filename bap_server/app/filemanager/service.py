import os
import logging
from app.config.common import config
from app.k8s_client.k8s_client import (
    create_deployment,
    create_service,
    delete_deployment,
    get_deployment_result,
)
from app.space.models import Space
from app.storage.database import sqlalchemy_session
from app.utils import file_storage

LOG = logging.getLogger(__name__)


def create_file_manager(space_name, request_cpu, request_memory, limit_cpu, limit_memory, space_id):
    app_name = space_name + "-file-manager"
    space_dir_path = os.path.join(config.DATA_STORAGE_PATH, space_name, config.PUBLIC_AREA.lstrip("/"))
    # command = ["node"]
    # args = ["--harmony", "index.js", "-p", str(config.FILE_MANAGER_CONTAINER_PORT), "-d",
    #         space_dir_path]
    # volumes = {space_dir_path: space_dir_path}
    command = ["/filebrowser"]
    config_path = os.path.join(config.DATA_STORAGE_PATH, ".filebrowser")
    os.makedirs(config_path, exist_ok=True)
    database_file = f"{config_path}/{space_name}_filebrowser.db"
    args = [f"--root={space_dir_path}", "--address=0.0.0.0", "--noauth",f"--database={database_file}", f"--"]
    # 复制文件到
    try:
        file_storage.copy(os.path.join(config.STATIC_DIR, "filemanager/config/filebrowser.db"), database_file)
    except Exception as e:
        LOG.error(f"copy filebrowser.db failed {str(e)}")
    volumes = {space_dir_path: space_dir_path, config_path: config_path}
    env = {"FB_BASEURL": "/" + config.FILE_MANAGER_PROXY_PREFIX + space_name + "_" + space_id}
    try:

        create_deployment(
            namespace=space_name,
            applicationName=app_name,
            image=config.FILE_MANAGER_IMAGE,
            containerPort=[config.FILE_MANAGER_CONTAINER_PORT],
            requestCpu=int(float(request_cpu) * 1000),
            requestMemory=int(float(request_memory) * 1024),
            limitCpu=int(float(limit_cpu) * 1000),
            limitMemory=int(float(limit_memory) * 1024),
            envs=env,
            nodeAffinity=None,
            podAffinity=None,
            command=command,
            args=args,
            volumesJson=volumes,
            hostPortUse=False,
        )
    except Exception as e:
        LOG.exception(e)
    try:

        create_service(
            namespace=space_name,
            service_name=app_name,
            container_ports=[config.FILE_MANAGER_CONTAINER_PORT],
            type="NodePort",
        )
    except Exception as e:
        LOG.exception(e)


def upgrade(space):
    error = []
    try:
        delete_deployment(space.name, space.name + "-file-manager")
    except Exception as e:
        error.append(str(e))
    try:
        delete_file_manager_router(space.id)
    except Exception as e:
        error.append(str(e))
    resources = config.FILE_MANAGER_RESOURCE.split(",")
    create_file_manager(
        space_name=space.name,
        request_cpu=resources[0],
        request_memory=resources[1],
        limit_cpu=resources[2],
        limit_memory=resources[3],
        space_id=space.id,
    )
    return {"error": error}, 200


def get_file_manager(space_id):
    with sqlalchemy_session() as session:
        space = session.query(Space).filter(Space.id == space_id).first()
        file_manager = {"space_id": space_id, "space_name": space.name, "status": "creating"}
        # "/" + config.FILE_MANAGER_PROXY_PREFIX + space.name + "_" + space.id + "/login/"
        if sync_file_manager(space, file_manager):
            file_manager["file_manager_url"] = (
                "/" + config.FILE_MANAGER_PROXY_PREFIX + space.name + "_" + space.id + "/"
            )
        return file_manager


def delete_file_manager_router(space_id):
    """
    由于删除namespace的时候 deployment和service都已经被删除了，所以只需要再删除路由即可
    :param space_id:
    :return:
    """
    pass
    # with sqlalchemy_session() as session:
    #     space = session.query(Space).filter(Space.id == space_id).first()
    #     delete_router_url(id=config.FILE_MANAGER_PROXY_PREFIX + space.name + space.id)


def sync_file_manager(space, file_manager):
    result = get_deployment_result(namespace=space.name, deployment_name=space.name + "-file-manager")
    if result["result"]:
        file_manager["status"] = "running"
        return True
    elif result["type"] == "CREATE_FAIL":
        file_manager["status"] = "fail"
    elif result["type"] == "CREATING":
        file_manager["status"] = "creating"
    elif result["type"] == "ERROR":
        file_manager["status"] = "insufficient"
