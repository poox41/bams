from uuid import uuid4
from flask import request
from flask_babel import gettext
from app.ai_frameworks.service import get_framework_by_id

from app.algorithm_development.models import (
    AlgorithmProject,
    ProjectType,
    WorkBench,
    WorkbenchTypeEnum,
    AlgorithmVersion,
)
from app.algorithm_development.schema import AlgorithmDevelopSchema, WorkBenchSchema, AlgorithmVersionSchema
from app.algorithm_development.service import (
    create_precode_dir,
    get_algorithm_version_by_id,
    list_algorithm_development_service,
    preprocesss_create_algorithm_task_project,
    update_algorithm_development,
    delete_algorithm_development,
    release_workbench_to_version,
    get_algorithm_development,
    list_algorithm_development_version,
)
from app.algorithm_development.workbench import (
    cancel_workbench_task,
    create_workbench_deployment,
    delete_workbench_task,
    get_project_workbench,
    restart_workbench_task,
    stop_workbench_task,
)
from app.blob.service import gen_download_file_url
from app.config.common import config
from app.datasets.service import get_dataset
from app.scheduler.models import TaskStatusEnum
from app.scheduler.utils import (
    check_resources_and_task_count,
)
from app.storage.database import sqlalchemy_session
from app.template.service import get_template_by_id
from app.utils import file_storage
from app.utils.api_exception import BadRequestException, ConflictException, NotFoundException
from flask import g


def create_algorithm_development_view(space_id):
    """算法开发创建项目"""
    algorithm_data, _ = AlgorithmDevelopSchema().load(request.get_json())

    with sqlalchemy_session() as session:
        if (
            session.query(AlgorithmProject)
            .filter(AlgorithmProject.name == algorithm_data["name"], AlgorithmProject.space_id == space_id)
            .first()
        ):
            raise ConflictException(gettext("algorithm project name already exists"))

        project_type = algorithm_data["project_type"]
        algorithm = AlgorithmProject(
            id=str(uuid4()),
            space_id=space_id,
            user_id=g.user.id,
            username=g.user.username,
            name=algorithm_data["name"],
            description=algorithm_data.get("description", ""),
            project_type=project_type,
            framework_id=algorithm_data["framework_id"],
            dataset_id=algorithm_data.get("dataset_id"),
        )
        if project_type == ProjectType.NoteBook:
            algorithm.project_type = ProjectType.NoteBook
            algorithm.dataset_id = algorithm_data["dataset_id"]
            algorithm.template_id = algorithm_data["template_id"]
        elif project_type == ProjectType.Task:
            algorithm.dataset_id = algorithm_data["dataset_id"]
            algorithm.project_type = ProjectType.Task
            preprocesss_create_algorithm_task_project(algorithm, algorithm_data["upload_id"])
        elif project_type == ProjectType.Visualization:
            algorithm.project_type = ProjectType.Visualization
        else:
            raise ConflictException(gettext("Unsupported project type"))
        session.add(algorithm)

    return algorithm


def list_algorithm_development_view(space_id):
    """算法开发项目列表"""
    name = request.args.get("name")
    project_type = request.args.get("project_type")
    return list_algorithm_development_service(space_id, name=name, project_type=project_type)


def update_algorithm_development_view(space_id, algorithm_id):
    """更新算法开发项目列表"""
    algorithm_data, _ = AlgorithmDevelopSchema(exclude=("id")).load(request.get_json())
    with sqlalchemy_session() as session:
        algorithm = (
            session.query(AlgorithmProject)
            .filter(AlgorithmProject.id == algorithm_id)
            .filter(AlgorithmProject.space_id == space_id)
            .first()
        )
        if not algorithm:
            raise NotFoundException(gettext("algorithm not found"))

        if algorithm_data.get("name"):
            algorithm.name = algorithm_data.get("name")

        if algorithm_data.get("description"):
            algorithm.description = algorithm_data.get("description")

        return update_algorithm_development(algorithm), 200


def delete_algorithm_development_view(space_id, algorithm_id):
    """删除算法开发项目"""
    with sqlalchemy_session() as session:
        algorithm = (
            session.query(AlgorithmProject)
            .filter(AlgorithmProject.space_id == space_id)
            .filter(AlgorithmProject.id == algorithm_id)
            .first()
        )
        return delete_algorithm_development(algorithm)


def get_algorithm_development_view(space_id, algorithm_id):
    """获取项目信息详情"""
    ai = get_algorithm_development(algorithm_id, space_id)
    if ai.dataset_id:
        ds = get_dataset(space_id, ai.dataset_id)
        if ds:
            setattr(ai, "dataset_name", ds.name)
            setattr(ai, "dataset_version", ds.version)
    workbench = get_project_workbench(ai.id)
    setattr(ai, "workbench_status", workbench.workbench_status if workbench else "")
    setattr(ai, "workbench_id", workbench.id if workbench else "")
    framework = get_framework_by_id(ai.framework_id)
    setattr(ai, "framework_name", framework.name if framework else "")
    if ai.template_id:
        tm = get_template_by_id(ai.template_id)
        setattr(ai, "template_name", tm.name if tm else "")
    else:
        setattr(ai, "template_name", "")
    return ai, 200


def create_algorithm_development_workbench_view(space_id, algorithm_id):
    """创建算法开发工作台"""
    workbench_data, _ = WorkBenchSchema(only=["container_resource_json"]).load(request.get_json())
    cpu = workbench_data["container_resource_json"].get("cpu")
    gpu = workbench_data["container_resource_json"].get("gpu")
    memory = workbench_data["container_resource_json"].get("memory")
    check_resources_and_task_count(space_id, cpu, gpu, memory)

    ai = get_algorithm_development(algorithm_id, space_id)

    if get_project_workbench(ai.id):
        raise ConflictException(gettext("workbench has been created"))

    # 检查数据集
    ds = get_dataset(space_id, ai.dataset_id)
    if not ds:
        raise NotFoundException(gettext("dataset not found"))

    # 获取默认代码文件位置
    code_true_path = file_storage.join(config.ALGORITHM_WORKSPACE_PATH, ai.id, "code")
    result_true_path = file_storage.join(config.ALGORITHM_WORKSPACE_PATH, ai.id, "result")

    with sqlalchemy_session() as session:
        workbench = session.query(WorkBench).filter(WorkBench.project_id == algorithm_id).first()
        if not workbench:
            workbench = WorkBench(
                id=str(uuid4()),
                space_id=space_id,
                project_id=algorithm_id,
                user_id=g.user.id,
                username=g.user.username,
                framework_id=ai.framework_id,
                workbench_type=WorkbenchTypeEnum.Algorithm,
                dataset_id=ai.dataset_id,
                code_path=file_storage.path_release(code_true_path),
                dataset_path=file_storage.path_release(ds.dataset_file_path),
                result_path=file_storage.path_release(result_true_path),
                container_dataset_path=config.NOTEBOOK_DIR + "/dataset",
                container_code_path=config.NOTEBOOK_DIR + "/code",
                container_result_path=config.NOTEBOOK_DIR + "/result",
                container_resource_json=workbench_data["container_resource_json"],
                template_id=ai.template_id,
            )
        file_storage.delete(code_true_path, ignore_errors=True)
        if ai.template_id:
            create_precode_dir(code_true_path, ai.template_id)
        else:
            file_storage.makedirs(code_true_path, ignore_errors=True)
        create_workbench_deployment(workbench, ai.name)
        session.add(workbench)

    return workbench


def get_algorithm_workbench_view(space_id, algorithm_id, workbench_id):
    return get_project_workbench(algorithm_id, workbench_id)


def algorithm_development_workbench_action_view(space_id, algorithm_id, workbench_id):
    """算法工作台操作"""
    req = request.get_json()
    status = req["status"]
    workbench = get_project_workbench(algorithm_id, workbench_id)
    if not workbench:
        raise NotFoundException(gettext("not found workbench"))
    with sqlalchemy_session() as session:
        if status == TaskStatusEnum.Cancel:
            status = cancel_workbench_task(workbench.id)
        elif status == TaskStatusEnum.Stopped:
            status = stop_workbench_task(workbench.id)
        elif status == TaskStatusEnum.Waiting:
            status = restart_workbench_task(workbench.id)
        else:
            raise BadRequestException(gettext("wrong status"))
    setattr(workbench, "workbench_status", status)
    return workbench


def delete_algorithm_development_workbench_view(space_id, algorithm_id, workbench_id):
    """关闭算法工作台"""
    delete_workbench_task(workbench_id)
    return {}, 200


def algorithm_release_view(space_id, algorithm_id):
    """发布算法"""
    version_schema, _ = AlgorithmVersionSchema(only=("version_tag", "description")).load(request.get_json())
    version_tag = version_schema["version_tag"]
    description = version_schema.get("description")
    return release_workbench_to_version(space_id, algorithm_id, version_tag, description=description)


def list_algorithm_development_version_view(space_id, algorithm_id):
    q = request.args.get("q")
    return list_algorithm_development_version(space_id, algorithm_id, name=q)


def download_algorithm_development_version_view(space_id, algorithm_id, version_id):
    """下载算法版本代码"""
    ver = get_algorithm_version_by_id(algorithm_id, version_id)
    # 打包的文件放到tmp下
    dst_path = file_storage.join(config.TEMP_IMG_DIR, algorithm_id)
    file_storage.makedirs(dst_path, ignore_errors=True)

    zip_name = file_storage.join(dst_path, version_id + ".zip")
    if not file_storage.exists(zip_name):
        file_storage.archive(file_storage.join(dst_path, ver.id), ver.code_dir)
    return {"url": gen_download_file_url(zip_name, filename=f"{ver.name}.zip")}, 200


def delete_algorithm_development_version_view(space_id, algorithm_id, version_id):
    """删除算法版本"""
    with sqlalchemy_session() as session:
        ver = (
            session.query(AlgorithmVersion)
            .filter(AlgorithmVersion.algorithm_id == algorithm_id, AlgorithmVersion.id == version_id)
            .first()
        )
        if not ver:
            raise NotFoundException(gettext("algorithm version does not exists"))
        ver.delete()
        file_storage.delete(ver.code_dir, ignore_errors=True)
    return {}, 200


def list_task_algorithm_project_dirs_view(space_id, algorithm_id):
    """列出任务式算法项目的目录"""
    al = get_algorithm_development(algorithm_id, space_id)
    if al.project_type != ProjectType.Task:
        raise BadRequestException(gettext("algorithm project type is not task"))
    meta = file_storage.list_dir_tree(al.code_dir)
    meta = ["/root"] + ["/root" + i.encode("cp437").decode("utf-8") for i in meta]
    return file_storage.parse_dir_tree2json(meta)["data"]


def list_task_algorithm_project_files_view(space_id, algorithm_id, dummy):
    """列出任务式算法项目的文件"""
    al = get_algorithm_development(algorithm_id, space_id)
    if dummy == "root":
        search_path = al.code_dir
    else:
        search_path = file_storage.join(al.code_dir, dummy[5:])
    q = request.args.get("q", "")
    # 使用file_storage.unpack文件名是cp437编码
    if q:
        q = q.encode("utf-8").decode("cp437")

    if al.project_type != ProjectType.Task:
        raise BadRequestException(gettext("algorithm project type is not task"))

    return [file_storage.basename(i.encode("cp437").decode("utf-8")) for i in file_storage.search_file(search_path, q)]


def get_task_project_file_view(space_id, algorithm_id, dummy):
    """获取任务时算法项目文件内容"""
    al = get_algorithm_development(algorithm_id, space_id)
    with file_storage.read(file_storage.join(al.code_dir, dummy[5:].encode("utf-8").decode("cp437")), "r") as f:
        content = f.read()
    return {"content": content}


def save_task_project_file_view(space_id, algorithm_id, dummy):
    """保存任务式算法项目文件内容"""
    req = request.get_json()
    content = req.get("content", "")
    al = get_algorithm_development(algorithm_id, space_id)
    with file_storage.read(file_storage.join(al.code_dir, dummy[5:].encode("utf-8").decode("cp437")), "w") as f:
        content = f.write(content)
    return {}


def get_workbench_view(space_id, algorithm_id, workbench_id):
    """获取工作台详情"""
    workbench = get_project_workbench(algorithm_id, workbench_id)
    return workbench, 200


def list_algorithm_development_all_view(space_id):
    """算法开发项目列表"""
    q = request.args.get("q")
    return list_algorithm_development_service(space_id, name=q, paginated=False)


def list_algorithm_development_version_all_view(space_id, algorithm_id):
    q = request.args.get("q")
    return list_algorithm_development_version(space_id, algorithm_id, name=q, paginated=False)
