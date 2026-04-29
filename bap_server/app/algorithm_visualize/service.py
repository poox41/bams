# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
import logging, time
from flask_babel import lazy_gettext as gettext
from sqlalchemy import or_, and_

from app.utils.api_exception import (
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.utils import file_storage
from app.config.common import config
from app.storage.database import sqlalchemy_session
from app.algorithm_development.service import get_algorithm_development
from app.ai_frameworks.models import FrameworkType
from app.trains_dev.models import TrainDevModel
from app.trains_dev.service import config_train as config_and_start_train
from app.scheduler.utils import (
    get_schedule_task_status_v2,
    stop_schedule_task_status,
    cancel_schedule_task_status,
)
from app.scheduler.models import TaskTypeEnum, TaskStatusEnum

from app.algorithm_visualize.models import BUILD_IN_COMPONENT_NOS
from app.algorithm_visualize.models import (
    ComponentModel,
    ComponentStatusEnum,
    ComponentSourceEnum,
    ComponentTypeEnum,
    ComponentIronEnum,
    PublicEnum,
    Canvas,
    CanvasStatusEnum,
)

LOG = logging.getLogger(__name__)


def list_components(space_id, algorithm_id, first_cat="", second_cat="", name=""):
    """
    获取组件列表
    """
    with sqlalchemy_session() as session:
        algorithm = get_algorithm_development(algorithm_id)
        filter_params = {
            # 项目组ID暂不做业务处理, 暂时去掉处理逻辑20220509
            # "or_params": [
            #     ComponentModel.space_id == space_id,
            #     ComponentModel.space_id == "",
            # ],
            "and_params": [
                ComponentModel.status == ComponentStatusEnum.Enable,
                ComponentModel.framework_id == algorithm.framework_id,
            ],
        }
        if name:
            filter_params["and_params"].append(
                ComponentModel.name.ilike("%{}%".format(name.replace("%", "\%")))
            )
        if first_cat:
            filter_params["and_params"].append(
                ComponentModel.first_category_id == first_cat
            )
        if second_cat:
            filter_params["and_params"].append(
                ComponentModel.second_category_id == second_cat
            )

        components = session.query(ComponentModel).filter(
            and_(*filter_params["and_params"]),
            # or_(*filter_params["or_params"]),
        )
        components = components.order_by(ComponentModel.created_at.desc()).all()
        if not components:
            raise NotFoundException(
                gettext("No components for this AI framework or this category")
            )

        # 组件icon设置
        for component in components:
            # if component.type == ComponentTypeEnum.DataImport:
            #     setattr(component, "icon_class", ComponentIronEnum.DataImport)
            # elif component.type == ComponentTypeEnum.DataCut:
            #     setattr(component, "icon_class", ComponentIronEnum.DataCut)
            if component.type == ComponentTypeEnum.DataSet:
                setattr(component, "icon_class", ComponentIronEnum.DataSet)
            elif component.type == ComponentTypeEnum.Algorithm:
                setattr(component, "icon_class", ComponentIronEnum.Algorithm)
            elif component.type == ComponentTypeEnum.Train:
                setattr(component, "icon_class", ComponentIronEnum.Train)
            elif component.type == ComponentTypeEnum.Validation:
                setattr(component, "icon_class", ComponentIronEnum.Validation)
    return components


def check_component_exists_by_name(name):
    with sqlalchemy_session() as session:
        train = (
            session.query(ComponentModel)
            .filter(
                ComponentModel.name == name,
            )
            .first()
        )
        return True if train else False


def create_component(component_data):
    """
    function: 创建组件
    """
    with sqlalchemy_session() as session:
        name = component_data.get("name")
        if check_component_exists_by_name(name):
            raise ConflictException(
                gettext("component with name {} already exists").format(name)
            )

        component = ComponentModel(
            name=name,
            source=ComponentSourceEnum.Customize,
            type=component_data.get("type"),
            status=ComponentStatusEnum.Enable,
            no=component_data.get("no"),
            description=component_data.get("description"),
            is_only_one=component_data.get("is_only_one"),
            run_params=component_data.get("run_params", []),
            input_params=component_data.get("input_params", []),
            output_params=component_data.get("output_params", []),
            first_category_id=component_data.get("first_category_id"),
            second_category_id=component_data.get("second_category_id"),
        )
        session.add(component)
        session.flush()

        LOG.info("{} component record created ! ".format(component.name))
        return {}, 201


def get_component(component_id):
    """
    获取组件详情
    """
    with sqlalchemy_session() as session:
        component = (
            session.query(ComponentModel)
            .filter(ComponentModel.id == component_id)
            .first()
        )
        if component.enable == ComponentStatusEnum.Unable:
            setattr(component, "warning", "disabled")
        return component


def update_component(component_id, component_data):
    """
    更新组件信息
    """
    component = get_component(component_id)
    if not component:
        raise NotFoundException(
            gettext("component with id {} does not exists".format(component_id))
        )

    # 内置组件禁止更改
    if component.source == ComponentSourceEnum.BuildIn:
        raise ForbiddenException(
            gettext("Built-in component is not allowed to be modified")
        )
    with sqlalchemy_session() as session:
        component.name = component_data.get("name")
        component.description = component_data.get("description")
        session.add(component)
        session.flush()

    return {}, 200


def save_canvas(space_id, algorithm_id, canvas_data, to_train=False):
    canvas = get_canvas(space_id, algorithm_id)
    with sqlalchemy_session() as session:
        # 若画布数据未归档, 直接替换当前画布数据
        if canvas and canvas.status == CanvasStatusEnum.Waiting:
            canvas.canvas_data = canvas_data.get("canvas_data")
            session.add(canvas)
            session.flush()
            if to_train:
                start_train_canvas(canvas, config=canvas_data.get("configure"))
            return {}, 201

        # 保存创建一条新纪录
        canvas = Canvas(
            name=canvas_data.get("name"),
            algorithm_id=algorithm_id,
            space_id=space_id,
            user_id=canvas_data.get("user_id"),
            user_name=canvas_data.get("username"),
            status=CanvasStatusEnum.Archived if to_train else CanvasStatusEnum.Waiting,
            description=canvas_data.get("description"),
            canvas_data=canvas_data.get("canvas_data", []),
        )
        session.add(canvas)
        session.flush()

        LOG.info("{} canvas record created ! ".format(canvas.name))
        if to_train:
            # 此次保存需要去训练当前画布内容
            start_train_canvas(canvas, config=canvas_data.get("configure"))
        return {}, 201


def get_canvas(space_id, algorithm_id):
    """
    获取当前可视化项目的最新画布
    """
    # 一个可视化项目可能有多份画布, 这里只取最新的
    with sqlalchemy_session() as session:
        canvas = (
            session.query(Canvas)
            .filter(Canvas.space_id == space_id, Canvas.algorithm_id == algorithm_id)
            .order_by(Canvas.created_at.desc())
            .first()
        )
        if not canvas:
            return {}
        train = get_train_by_canvas(algorithm_id, canvas.id)
        train_status = ""
        if train:
            train_status, msg = get_schedule_task_status_v2(
                TaskTypeEnum.Train, train.id
            )
        setattr(canvas, "run_status", train_status)
        return canvas


def get_canvas_by_id(canvas_id):
    with sqlalchemy_session() as session:
        canvas = session.query(Canvas).filter(Canvas.id == canvas_id).first()

        return canvas


def get_train_by_canvas(algorithm_id, canvas_id):
    """
    根据画布获取对应的训练信息
    """
    with sqlalchemy_session() as session:
        train = (
            session.query(TrainDevModel)
            .filter(
                TrainDevModel.canvas_id == canvas_id,
                TrainDevModel.algorithm_id == algorithm_id,
            )
            .first()
        )
        return train


def fetch_train_info_from_canvas_data(canvas_data):
    """
    从画布数据中提取一些有用的输入/运行桩值
    """
    data_info = {}
    for ca in canvas_data:
        if ca.get("type") == "dataSet" and ca.get("second_category_id") == "10":
            for run in ca.get("run_params"):
                if run.get("type") == "Dataset":
                    data_info["dataset_id"] = run.get("value", {}).get("id") or run.get(
                        "default", {}
                    ).get("id")
        if ca.get("type") == "train":
            for run in ca.get("run_params"):
                if run.get("name") == "run_command":
                    data_info["run_commands"] = run.get("value") or run.get("default")
    return data_info


def fetch_params_from_canvas_data(canvas_data):
    """
    从画布数据中提取一些有用的输入/运行桩值
    """
    data_info = {}
    for ca in canvas_data:
        # 数据导入组件
        if ca.get("type") == "dataSet" and ca.get("second_category_id") == "10":
            params = {}
            for run in ca.get("run_params"):
                if run.get("type") == "Dataset":
                    params["dataset_id"] = run.get("value", {}).get("id")
            data_info[ca["id"]] = params

        # 数据分割组件
        elif ca.get("type") == "dataSet" and ca.get("second_category_id") == "11":
            params = {}
            for run in ca.get("run_params"):
                if run.get("name") == "split_ratio":
                    params["split_ratio"] = run.get("value") or run.get("default")
            data_info[ca["id"]] = params

        # 数据转换组件
        elif ca.get("type") == "dataSet" and ca.get("second_category_id") == "12":
            params = {}
            for run in ca.get("run_params"):
                if run.get("name") == "resize":
                    params["resize"] = run.get("value") or run.get("default")
                elif run.get("name") == "resize_type":
                    params["resize_type"] = run.get("value") or run.get("default")
                elif run.get("name") == "mean":
                    params["mean"] = run.get("value") or run.get("default")
                elif run.get("name") == "std":
                    params["std"] = run.get("value") or run.get("default")
            data_info[ca["id"]] = params

        # 训练组件
        elif ca.get("type") == "train":
            params = {}
            for run in ca.get("run_params"):
                if run.get("name") == "run_command":
                    params["run_command"] = run.get("value") or run.get("default")
                if run.get("name") == "epochs":
                    params["epochs"] = run.get("value") or run.get("default")
            data_info[ca["id"]] = params

        # 算法组件
        elif ca.get("type") == "algorithm":
            params = {}
            for run in ca.get("run_params"):
                if run.get("name") == "class_num":
                    params["class_num"] = run.get("value") or run.get("default")
            data_info[ca["id"]] = params

        # 验证组件
        elif ca.get("type") == "train":
            # 验证组件暂无运行参数
            pass
    return data_info


def create_train_by_canvas(canvas):
    """
    根据画布创建一条训练记录
    """
    # 提取画布中数据
    train_info = fetch_train_info_from_canvas_data(canvas.canvas_data)

    with sqlalchemy_session() as session:
        train = TrainDevModel(
            name=canvas.algorithm.name + str(round(time.time()))
            if canvas.algorithm
            else canvas.algorithm.id,
            space_id=canvas.space_id,
            user_id=canvas.user_id,
            username=canvas.user_name,
            canvas_id=canvas.id,
            running_time="0",
            end_time="",
            run_command=train_info.get("run_command", "python train.py"),
            dataset_id=train_info.get("dataset_id"),
            framework_id=canvas.algorithm.framework_id,
            algorithm_id=canvas.algorithm_id,
            description=canvas.description,
        )
        session.add(train)
        return train


def parse_canvas_data(canvas_data):
    """
    解析画布数据, 获取有序的组件list
    """
    # 重新组装组件数据:  能够根据组件ID取到组件信息
    new_data = {}
    for c in canvas_data:
        new_data[c["id"]] = c
    # 设置存放有顺序的组件list
    order_list = []
    # 设置存放组件递归深度的dict
    deep_dic = {}

    # 递归函数需要做的事情: 1. 根据组件ID取到下一个组件信息, 特别是target  2. 更新递归深度信息: 规则: 不同的递归链得到的深度取最大值
    # c: 当前组件信息, deep: 当前递归深度
    def func(c, deep):
        # 记录当前组件的递归深度
        if deep_dic.get(c["id"]):
            if deep_dic[c["id"]] < deep:
                deep_dic.update({c["id"]: deep})
        else:
            deep_dic.update({c["id"]: deep})
        # 取下一个组件信息:
        next_cos = c.get("output_params")
        if next_cos:
            for next_co in next_cos:
                if next_co.get("target"):
                    func(new_data[next_co["target"]["cell"]], deep + 1)

    # 找出所有没有输入点的组件进行递归
    for co in canvas_data:
        deep = 1
        if not co.get("input_params"):
            # 递归寻求完整链路, 对每个组件进行分 "层" 标记
            func(co, deep)

    # 对深度字典进行排序
    order_deep_dic = sorted(deep_dic.items(), key=lambda v: v[1])

    # 根据深度信息对组件进行有序插入组件list
    # 生成有序的组件列表
    for co in order_deep_dic:
        order_list.append(new_data[co[0]])

    return order_list


def create_train_main_code(order_list, input_relation_dict):
    """
    生成训练文件的main函数
    """
    main_file_lines = [
        "",
        "",
        "def main():",
        "    logging.info('start training')",
    ]

    for co in order_list:
        # 有输入没输出的组件
        if co["input_params"] and (not co["output_params"]):
            # 确定输入
            input_p = []
            for p in co["input_params"]:
                input_p.append(
                    f"{input_relation_dict[p['source']['cell']]}_{p['source']['port']}"
                )
            main_file_lines.append("")
            main_file_lines.append(
                f"    {input_relation_dict[co['id']]}({', '.join(input_p)})"
            )
        # 有输出没输入的组件
        elif co["output_params"] and (not co["input_params"]):
            # 确定输出
            output_p = []
            for p in co["output_params"]:
                output_p.append(f"{input_relation_dict[co['id']]}_{p['id']}")
            main_file_lines.append("")
            main_file_lines.append(
                f"    {', '.join(output_p)} = {input_relation_dict[co['id']]}()"
            )
        # 有输出有输入的组件
        elif co["output_params"] and co["input_params"]:
            # 确定输入
            input_p = []
            for p in co["input_params"]:
                input_p.append(
                    f"{input_relation_dict[p['source']['cell']]}_{p['source']['port']}"
                )

            # 确定输出
            output_p = []
            for p in co["output_params"]:
                output_p.append(f"{input_relation_dict[co['id']]}_{p['id']}")
            main_file_lines.append("")
            main_file_lines.append(
                f"    {', '.join(output_p)} = {input_relation_dict[co['id']]}({', '.join(input_p)})"
            )
    return main_file_lines


def create_yolov5_train_main_code(order_list, input_relation_dict):
    """
    生成训练文件的main函数
    """
    main_file_lines = [
        "",
        "",
        "def main():",
        "    logging.info('start training')",
    ]

    for co in order_list:
        # 有输入没输出的组件
        if co["input_params"] and (not co["output_params"]):
            # 确定输入
            input_p = []
            for p in co["input_params"]:
                input_p.append(
                    f"{input_relation_dict[p['source']['cell']]}_{p['source']['port']}"
                )
            main_file_lines.append("")
            main_file_lines.append(
                f"    {input_relation_dict[co['id']]}({', '.join(input_p)})"
            )
        # 有输出没输入的组件
        elif co["output_params"] and (not co["input_params"]):
            # 确定输出
            output_p = []
            for p in co["output_params"]:
                output_p.append(f"{input_relation_dict[co['id']]}_{p['id']}")
            main_file_lines.append("")
            main_file_lines.append(
                f"    {', '.join(output_p)} = {input_relation_dict[co['id']]}()"
            )
        # 有输出有输入的组件
        elif co["output_params"] and co["input_params"]:
            # 确定输入
            input_p = []
            for p in co["input_params"]:
                input_p.append(
                    f"{input_relation_dict[p['source']['cell']]}_{p['source']['port']}"
                )

            # 确定输出
            output_p = []
            for p in co["output_params"]:
                output_p.append(f"{input_relation_dict[co['id']]}_{p['id']}")
            main_file_lines.append("")
            main_file_lines.append(
                f"    {', '.join(output_p)} = {input_relation_dict[co['id']]}({', '.join(input_p)})"
            )
    return main_file_lines


def fetch_component_paths(nos):
    """
    根据组件no获取组件模板存放路径
    """
    with sqlalchemy_session() as session:
        component_paths = {}
        components = (
            session.query(ComponentModel).filter(ComponentModel.no.in_(nos)).all()
        )
        for co in components:
            component_paths[co.no] = co.path
        return component_paths


def automatic_create_code(canvas, component_list, train, ai_type):
    """
    根据有序的组件list自动生成训练使用代码
    """
    code_path = f"workspace/train/{train.id}/code"
    log_path = f"workspace/train/{train.id}/log"
    code_file_path = file_storage.join(code_path, "train.py")

    # 生成代码目录并将相关组件模板放到该目录
    file_storage.makedirs(code_path, ignore_errors=True)
    file_storage.makedirs(log_path, ignore_errors=True)

    # 批量获取组件存放path
    nos = list(set([co["no"] for co in component_list]))
    paths = fetch_component_paths(nos)
    # 导入日志组件
    file_storage.copy(
        file_storage.join(config.STATIC_DIR, "precode/components/logs.py"),
        file_storage.join(code_path, "logs.py"),
    )
    # 导入工具包
    if "yolov5" in canvas.canvas_data[0]["name"]:
        file_storage.copy(
            file_storage.join(config.STATIC_DIR, "precode/yolov5-demo/model_tool.py"),
            file_storage.join(code_path, "model_tool.py"),
        )
        # file_storage.copy(
        #     file_storage.join(config.STATIC_DIR, "precode/yolov5-demo/yolov5s.pt"),
        #     file_storage.join(code_path, "yolov5s.pt"),
        # )
    for c in component_list:
        c["path"] = paths.get(c["no"])
        # 内置组件
        if c.get("path") and c["source"] == ComponentSourceEnum.BuildIn:
            file_storage.copy(
                file_storage.join(config.STATIC_DIR, c.get("path")),
                file_storage.join(code_path, file_storage.basename(c.get("path"))),
            )
        # 用户自定义组件
        elif c.get("path") and c["source"] == ComponentSourceEnum.Customize:
            file_storage.copy(
                file_storage.path_hijack(c.get("path")),
                file_storage.join(code_path, file_storage.basename(c.get("path"))),
            )

    with sqlalchemy_session() as session:
        # 直接将代码目录放到相应的训练任务上
        train.code_file_path = code_path
        session.add(train)

    base_file_lines = []
    # 开始生成代码
    # Pytorch框架训练代码
    if ai_type == FrameworkType.PyTorch:
        base_file_lines = create_pytorch_train_code(component_list)
    if "yolov5" in canvas.canvas_data[0]["name"]:
        base_file_lines = create_pytorch_yolov5_train_code(component_list)
    # TensorFlow框架训练代码
    elif ai_type == FrameworkType.TensorFlow:
        base_file_lines = create_tensorflow_train_code(component_list)

    with file_storage.write(code_file_path) as f:
        f.write("\n".join(base_file_lines))

    return code_path


def create_pytorch_train_code(component_list):
    # 各组件运行参数获取
    params = fetch_params_from_canvas_data(component_list)
    base_file_lines = [
        "import logging",
        "import sys",
        "",
        "from logs import log_and_status_wrap",
        "logging.basicConfig(stream=sys.stdout)",
        "logging.getLogger().setLevel(logging.INFO)",
    ]

    deep = 1
    input_relation_dict = {}
    for co in component_list:
        # 数据导入组件代码生成
        if co.get("type") == "dataSet" and co.get("second_category_id") == "10":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}():",
                '    """数据导入"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import DatasetImport as D{deep}",
                "    dataset_path = '/workspace/dataset'",
                f"    d{deep} = D{deep}()",
                f"    out_dataset_path = d{deep}.run(dataset_path)",
                "    return out_dataset_path",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 数据分割组件代码生成
        if co.get("type") == "dataSet" and co.get("second_category_id") == "11":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(dataset_path):",
                '    """数据分割"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import DatasetCut as D{deep}",
                f"    split_ratio = {params.get(co['id'], {}).get('split_ratio')}",
                f"    d{deep} = D{deep}(dataset_path=dataset_path)",
                f"    train_dataset, val_dataset = d{deep}.run(split_ratio=split_ratio)",
                "    return train_dataset, val_dataset",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 数据转换组件代码生成
        if co.get("type") == "dataSet" and co.get("second_category_id") == "12":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(dataset):",
                '    """数据转换"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import DatasetConvert as D{deep}",
                f"    run_resize = {params.get(co['id'], {}).get('resize')}",
                f"    run_resize_type = '{params.get(co['id'], {}).get('resize_type')}'",
                f"    run_mean = '{params.get(co['id'], {}).get('mean')}'",
                f"    run_std = '{params.get(co['id'], {}).get('std')}'",
                f"    d{deep} = D{deep}(dataset=dataset)",
                f"    dataset = d{deep}.run(resize=run_resize, resize_type=run_resize_type, mean=run_mean, std=run_std)",
                "    return dataset",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 算法组件代码生成
        if co.get("type") == "algorithm":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}():",
                '    """创建网络"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Algorithm as A{deep}",
                f"    run_num_class = {params.get(co['id'], {}).get('class_num')}",
                f"    a{deep} = A{deep}()",
                f"    net = a{deep}.run(num_class=run_num_class)",
                "    logging.info(net)",
                "    return net",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 训练组件代码生成
        if co.get("type") == "train":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(net, dataset):",
                '    """训练"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Train as T{deep}",
                f"    run_epochs = {params.get(co['id'], {}).get('epochs')}",
                f"    t{deep} = T{deep}(net=net, dataset=dataset)",
                f"    model = t{deep}.run(epochs=run_epochs)",
                "    return model",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 验证组件代码生成
        if co.get("type") == "validation":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(dataset, model):",
                '    """验证"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Validation as V{deep}",
                f"    v{deep} = V{deep}(dataset=dataset, model=model)",
                f"    v{deep}.run()",
                "    return",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue
    main_file_lines = create_train_main_code(component_list, input_relation_dict)
    base_file_lines.extend(main_file_lines)
    run_file_lines = ["", "", "if __name__ == '__main__':", "   main()"]
    base_file_lines.extend(run_file_lines)
    return base_file_lines


def create_pytorch_yolov5_train_code(component_list):
    # 各组件运行参数获取
    params = fetch_params_from_canvas_data(component_list)
    base_file_lines = [
        "from model_tool import *",
        "import logging",
        "import sys",
        "",
        "from logs import log_and_status_wrap",
        "logging.basicConfig(stream=sys.stdout)",
        "logging.getLogger().setLevel(logging.INFO)",
    ]
    # base_file_lines = [
    #     "from model_tool import *",
    # ]

    deep = 1
    input_relation_dict = {}
    for co in component_list:
        # 数据导入组件代码生成
        if co.get("type") == "dataSet" and co.get("second_category_id") == "10":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}():",
                '    """数据导入"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import DatasetImport as A{deep}",
                f"    a{deep} = A{deep}()",
                "    dataset_path = '/workspace/dataset'",
                f"    train_path, val_path, test_path = a{deep}.run(dataset_path)",
                "    return train_path, val_path, test_path",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue
        # 算法组件代码生成
        if co.get("type") == "algorithm":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}():",
                '    """创建网络"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Model_Algorith as A{deep}",
                f"    a{deep} = A{deep}()",
                f"    model_net1, model_net2, ckpt, csd = a{deep}.run()",
                "    return model_net1, model_net2, ckpt, csd",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue
        # 数据加载组件代码生成
        if co.get("type") == "dataSet" and co.get("second_category_id") == "12":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(model_net1, train_path, val_path):",
                '    """数据加载"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Dataset as D{deep}",
                f"    d{deep} = D{deep}(model_net1, train_path, val_path)",
                f"    dataset, train_loader, val_loader = d{deep}.run()",
                "    return dataset, train_loader, val_loader",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 训练组件代码生成
        if co.get("type") == "train":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(model_net2, train_loader, val_loader, ckpt, csd, dataset):",
                '    """训练"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Train as T{deep}",
                f"    run_epochs = {params.get(co['id'], {}).get('epochs')}",
                f"    t{deep} = T{deep}(model_net2, train_loader, val_loader, dataset, ckpt, csd)",
                f"    model_dir = t{deep}.run(epochs=run_epochs)",
                "    return model_dir",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 验证组件代码生成
        if co.get("type") == "validation":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(model_dir, test_path):",
                '    """验证"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import detect as V{deep}",
                f"    v{deep} = V{deep}(model_dir, test_path)",
                f"    v{deep}.run()",
                "    return",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue
    main_file_lines = create_yolov5_train_main_code(component_list, input_relation_dict)
    base_file_lines.extend(main_file_lines)
    run_file_lines = ["", "", "if __name__ == '__main__':", "   main()"]
    base_file_lines.extend(run_file_lines)
    return base_file_lines


def create_tensorflow_train_code(component_list):
    """
    生成tensorflow 框架的训练代码
    """

    # 各组件运行参数获取
    params = fetch_params_from_canvas_data(component_list)
    base_file_lines = [
        "import logging",
        "import sys",
        "",
        "from logs import log_and_status_wrap",
        "logging.basicConfig(stream=sys.stdout)",
        "logging.getLogger().setLevel(logging.INFO)",
    ]

    deep = 1
    input_relation_dict = {}
    for co in component_list:
        # 数据导入组件代码生成
        if co.get("type") == "dataSet" and co.get("second_category_id") == "10":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}():",
                '    """数据导入"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import DatasetImport as D{deep}",
                "    dataset_path = '/workspace/dataset'",
                f"    d{deep} = D{deep}()",
                f"    out_dataset_path = d{deep}.run(dataset_path)",
                "    return out_dataset_path",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 数据分割组件代码生成
        if co.get("type") == "dataSet" and co.get("second_category_id") == "11":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(dataset_path):",
                '    """数据分割"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import DatasetCut as D{deep}",
                f"    split_ratio = {params.get(co['id'], {}).get('split_ratio')}",
                f"    d{deep} = D{deep}(dataset_path=dataset_path)",
                f"    train_dataset, val_dataset = d{deep}.run(split_ratio=split_ratio)",
                "    return train_dataset, val_dataset",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 数据转换组件代码生成
        if co.get("type") == "dataSet" and co.get("second_category_id") == "12":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(dataset):",
                '    """数据转换"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import DatasetConvert as D{deep}",
                f"    run_resize = {params.get(co['id'], {}).get('resize')}",
                f"    d{deep} = D{deep}(dataset=dataset)",
                f"    dataset = d{deep}.run(resize=run_resize)",
                "    return dataset",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 算法组件代码生成
        if co.get("type") == "algorithm":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}():",
                '    """创建网络"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Algorithm as A{deep}",
                f"    run_num_class = {params.get(co['id'], {}).get('class_num')}",
                f"    a{deep} = A{deep}()",
                f"    net = a{deep}.run(num_class=run_num_class)",
                "    logging.info(net)",
                "    return net",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 训练组件代码生成
        if co.get("type") == "train":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(net, dataset):",
                '    """训练"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Train as T{deep}",
                f"    run_epochs = {params.get(co['id'], {}).get('epochs')}",
                f"    t{deep} = T{deep}(net=net, dataset=dataset)",
                f"    model = t{deep}.run(epochs=run_epochs)",
                "    return model",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue

        # 验证组件代码生成
        if co.get("type") == "validation":
            file_lines = [
                "",
                "",
                f"@log_and_status_wrap('{co['id']}')",
                f"def f{deep}(dataset, model):",
                '    """验证"""',
                f"    from {file_storage.basename(co.get('path')).replace('.py', '')} import Validation as V{deep}",
                f"    v{deep} = V{deep}(dataset=dataset, model=model)",
                f"    v{deep}.run()",
                "    return",
            ]
            base_file_lines.extend(file_lines)
            input_relation_dict[co["id"]] = f"f{deep}"
            deep += 1
            continue
    main_file_lines = create_train_main_code(component_list, input_relation_dict)
    base_file_lines.extend(main_file_lines)
    run_file_lines = ["", "", "if __name__ == '__main__':", "   main()"]
    base_file_lines.extend(run_file_lines)
    return base_file_lines


def start_train_canvas(canvas, config=None):
    """
    开启当前画布的训练
    """
    # try:
    with sqlalchemy_session() as session:
        # 根据画布生成训练记录
        train = create_train_by_canvas(canvas)

        # 解析画布数据, 获取有序的组件list
        component_list = parse_canvas_data(canvas.canvas_data)

        # 根据组件list生成画布训练使用代码
        code_path = automatic_create_code(
            canvas, component_list, train, canvas.algorithm.framework.frame_type
        )

        # 配置并启动训练
        config_and_start_train(canvas.space_id, train.id, config)
        # 更新画布状态
        canvas.status = CanvasStatusEnum.Archived
        session.add(canvas)
    # except Exception as e:
    #     # 训练失败删除生成的代码目录
    #     # file_storage.delete(code_path, ignore_errors=True)
    #     raise ConflictException(str(e))


def delete_canvas_training(algorithm_id, canvas_id):
    """
    停止训练, 退出训练模式
    """
    train = get_train_by_canvas(algorithm_id, canvas_id)
    if not train:
        raise NotFoundException(
            gettext("train with canvas_id {} not exists".format(canvas_id))
        )

    # 退出训练模式后源画布数据已归档, 需要重新生成一份新的画布
    with sqlalchemy_session() as session:
        canvas = session.query(Canvas).filter(Canvas.id == canvas_id).first()
        new_canvas = Canvas(
            name=canvas.name,
            algorithm_id=algorithm_id,
            space_id=canvas.space_id,
            user_id=canvas.user_id,
            user_name=canvas.user_name,
            status=CanvasStatusEnum.Waiting,
            canvas_data=canvas.canvas_data,
        )
        session.add(new_canvas)
    return {}, 200


def cancel_canvas_training(algorithm_id, canvas_id):
    """
    取消排队
    """
    train = get_train_by_canvas(algorithm_id, canvas_id)
    if not train:
        raise NotFoundException(
            gettext("train with canvas_id {} not exists".format(canvas_id))
        )

    # 与调度服务交换数据
    cancel_schedule_task_status(train.id)
    return {}, 200


def stop_canvas_training(algorithm_id, canvas_id):
    """
    终止训练
    """
    train = get_train_by_canvas(algorithm_id, canvas_id)
    if not train:
        raise NotFoundException(
            gettext("train with canvas_id {} not exists".format(canvas_id))
        )

    # 与调度服务交换数据
    stop_schedule_task_status(train.id)
    return {}, 200


def get_component_log_by_id(path, component_id):
    """
    通过组件id获取日志, 仅在画布训练记录存在时有效
    """
    log_file = file_storage.join(path, f"{component_id}.log")
    if file_storage.exists(log_file):
        with file_storage.read(log_file, "r") as f:
            return {"log": f.read()}
    else:
        raise NotFoundException(gettext("not found component log"))


def get_all_component_status(path, train_status):
    """
    获取路径下的组件状态文件
    :return:  {"component_id": status}
    """
    component_status_map = {}
    flag_files = file_storage.search_file(path, ".flag")
    for i in flag_files:
        component_id, flag_status, _ = file_storage.basename(i).split(".")
        if flag_status == "done":
            with file_storage.read(i, "r") as f:
                component_status_map[component_id] = f.read()
        else:
            component_status_map.setdefault(component_id, "RUNNING")
    # 如果主任务被终止, 将正在运行中的组件状态更改为STOP
    if train_status == TaskStatusEnum.Stopped:
        for k, v in component_status_map.items():
            if v == "RUNNING":
                component_status_map[k] = "STOP"
    return component_status_map


def init_component():
    """预置组件初始化"""
    with sqlalchemy_session() as session:
        components = session.query(ComponentModel).filter().all()
        if not components:
            # 数据导入组件
            component0 = ComponentModel(
                no="1",
                name="数据导入",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.DataSet,
                status=ComponentStatusEnum.Enable,
                description="内置的Pytorch数据导入组件, 用以接收数据集的导入",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="2",
                second_category_id="10",
                path="precode/components/dataset_1.py",
                run_params=[
                    {
                        "name": "data_import",
                        "index": 1,
                        "type": "Dataset",
                        "help": "设置数据集路径",
                        "field": "select",
                        "default": {},
                        "value": {},
                        "required": True,
                    },
                ],
                input_params=[],
                output_params=[
                    {
                        "name": "dataset_out",
                        "index": 1,
                        "type": "Dataset",
                        "help": "数据输出",
                        "required": True,
                    },
                ],
            )
            session.add(component0)
            session.flush()
            LOG.info("component {}  created ! ".format(component0.name))

            # 数据分割
            component1 = ComponentModel(
                no="2",
                name="数据分割",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.DataSet,
                status=ComponentStatusEnum.Enable,
                description="内置的数据分割组件, 用以接收数据集的输出, 并对数据集进行分割",
                is_only_one=False,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="2",
                second_category_id="11",
                path="precode/components/dataset_2.py",
                run_params=[
                    {
                        "name": "split_ratio",
                        "index": 1,
                        "help": "分割比例",
                        "default": 0.8,
                        "field": "input",
                        "required": False,
                    }
                ],
                input_params=[
                    {
                        "name": "dataset_import",
                        "index": 1,
                        "type": "Dataset",
                        "help": "接收数据集",
                        "required": True,
                    },
                ],
                output_params=[
                    {
                        "name": "dataset_train",
                        "index": 1,
                        "type": "Dataset",
                        "help": "训练数据集",
                        "required": True,
                    },
                    {
                        "name": "dataset_validation",
                        "index": 2,
                        "type": "Dataset",
                        "help": "验证数据集",
                        "required": True,
                    },
                ],
            )
            session.add(component1)
            session.flush()
            LOG.info("component {}  created ! ".format(component1.name))

            # 数据转换
            component2 = ComponentModel(
                no="3",
                name="数据转换",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.DataSet,
                status=ComponentStatusEnum.Enable,
                description="内置的数据转换组件, 用以对数据集数据进行转换",
                is_only_one=False,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="2",
                second_category_id="12",
                path="precode/components/dataset_3.py",
                run_params=[
                    {
                        "name": "resize",
                        "index": 1,
                        "help": "裁剪大小",
                        "default": 224,
                        "value": "",
                        "field": "input",
                        "required": False,
                    },
                    {
                        "name": "resize_type",
                        "index": 2,
                        "help": "裁剪方式",
                        "default": "center",
                        "value": "",
                        "field": "input",
                        "required": False,
                    },
                    {
                        "name": "mean",
                        "index": 3,
                        "help": "均值",
                        "default": "0.485,0.456,0.406",
                        "value": "",
                        "field": "input",
                        "required": False,
                    },
                    {
                        "name": "std",
                        "index": 4,
                        "help": "方差",
                        "default": "0.229,0.224,0.225",
                        "value": "",
                        "field": "input",
                        "required": False,
                    },
                ],
                input_params=[
                    {
                        "name": "dataset_import",
                        "index": 1,
                        "type": "Dataset",
                        "help": "接收数据集",
                        "required": True,
                    },
                ],
                output_params=[
                    {
                        "name": "dataset_out",
                        "index": 1,
                        "type": "Dataset",
                        "help": "数据输出",
                        "required": True,
                    },
                ],
            )
            session.add(component2)
            session.flush()
            LOG.info("component {}  created ! ".format(component2.name))

            # VGG16算法
            component3 = ComponentModel(
                no="4",
                name="VGG16算法",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Algorithm,
                status=ComponentStatusEnum.Enable,
                description="内置的算法组件, 用以对模型进行训练",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="3",
                second_category_id="8",
                path="precode/components/algorithm_1.py",
                run_params=[
                    {
                        "name": "class_num",
                        "index": 1,
                        "default": 2,
                        "help": "分类数量",
                        "required": False,
                        "field": "input",
                    }
                ],
                input_params=[],
                output_params=[
                    {
                        "name": "output_net",
                        "index": 1,
                        "type": "Net",
                        "help": "算法模型网络输出",
                        "required": True,
                    },
                ],
            )
            session.add(component3)
            session.flush()
            LOG.info("component {}  created ! ".format(component3.name))

            # 训练组件
            component4 = ComponentModel(
                no="5",
                name="图像分类训练",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Train,
                status=ComponentStatusEnum.Enable,
                description="计算机视觉图像分类训练组件，输入epochs确定训练轮数",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="4",
                second_category_id="6",
                path="precode/components/train_1.py",
                run_params=[
                    {
                        "name": "epochs",
                        "type": "String",
                        "default": 5,
                        "value": "",
                        "help": "训练轮数",
                        "required": False,
                        "field": "input",
                    }
                ],
                input_params=[
                    {
                        "name": "algorithm_net",
                        "index": 1,
                        "type": "Net",
                        "help": "算法网络输入",
                        "required": True,
                    },
                    {
                        "name": "dataset_train",
                        "index": 2,
                        "type": "Dataset",
                        "help": "训练数据集",
                        "required": True,
                    },
                ],
                output_params=[
                    {
                        "name": "model_out",
                        "type": "Model",
                        "help": "训练模型输出",
                        "required": True,
                    },
                ],
            )
            session.add(component4)
            session.flush()
            LOG.info("component {}  created ! ".format(component4.name))

            # 验证组件
            component5 = ComponentModel(
                no="6",
                name="图像分类验证",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Validation,
                status=ComponentStatusEnum.Enable,
                description="计算机视觉图像分类验证组件",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="5",
                second_category_id="13",
                path="precode/components/validation_1.py",
                run_params=[],
                input_params=[
                    {
                        "name": "dataset_in",
                        "index": 1,
                        "type": "Dataset",
                        "help": "验证数据集",
                        "required": True,
                    },
                    {
                        "name": "model_in",
                        "index": 2,
                        "type": "Model",
                        "help": "训练模型",
                        "required": True,
                    },
                ],
                output_params=[],
            )
            session.add(component5)
            session.flush()
            LOG.info("component {}  created ! ".format(component5.name))

            # TF数据导入组件
            component6 = ComponentModel(
                no="7",
                name="数据导入(TF)",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.DataSet,
                status=ComponentStatusEnum.Enable,
                description="内置的TensorFlow数据导入组件, 用以接收数据集的导入",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="2",
                first_category_id="2",
                second_category_id="10",
                path="precode/components/tf_dataset_import.py",
                run_params=[
                    {
                        "name": "data_import",
                        "index": 1,
                        "type": "Dataset",
                        "help": "设置数据集路径",
                        "field": "select",
                        "default": {},
                        "value": {},
                        "required": True,
                    },
                ],
                input_params=[],
                output_params=[
                    {
                        "name": "dataset_out",
                        "index": 1,
                        "type": "Dataset",
                        "help": "数据集输出",
                        "required": True,
                    },
                ],
            )
            session.add(component6)
            session.flush()
            LOG.info("component {}  created ! ".format(component6.name))

            # TF数据分割
            component7 = ComponentModel(
                no="8",
                name="数据分割(TF)",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.DataSet,
                status=ComponentStatusEnum.Enable,
                description="内置的TensorFlow数据分割组件, 用以接收数据集的输出, 并对数据集进行分割",
                is_only_one=False,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="2",
                first_category_id="2",
                second_category_id="11",
                path="precode/components/tf_dataset_cut.py",
                run_params=[
                    {
                        "name": "split_ratio",
                        "index": 1,
                        "help": "分割比例",
                        "default": 0.8,
                        "field": "input",
                        "required": False,
                    }
                ],
                input_params=[
                    {
                        "name": "dataset_import",
                        "index": 1,
                        "type": "Dataset",
                        "help": "接收数据集",
                        "required": True,
                    },
                ],
                output_params=[
                    {
                        "name": "dataset_train",
                        "index": 1,
                        "type": "Dataset",
                        "help": "训练数据集",
                        "required": True,
                    },
                    {
                        "name": "dataset_validation",
                        "index": 2,
                        "type": "Dataset",
                        "help": "验证数据集",
                        "required": True,
                    },
                ],
            )
            session.add(component7)
            session.flush()
            LOG.info("component {}  created ! ".format(component7.name))

            # TF数据转换
            component8 = ComponentModel(
                no="9",
                name="数据转换(TF)",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.DataSet,
                status=ComponentStatusEnum.Enable,
                description="内置的TensorFlow数据转换组件, 用以对数据集数据进行转换",
                is_only_one=False,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="2",
                first_category_id="2",
                second_category_id="12",
                path="precode/components/tf_dataset_convert.py",
                run_params=[
                    {
                        "name": "resize",
                        "index": 1,
                        "help": "裁剪大小",
                        "default": (224, 224),
                        "value": "",
                        "field": "input",
                        "required": False,
                    }
                ],
                input_params=[
                    {
                        "name": "dataset_import",
                        "index": 1,
                        "type": "Dataset",
                        "help": "接收数据集",
                        "required": True,
                    },
                ],
                output_params=[
                    {
                        "name": "dataset_out",
                        "index": 1,
                        "type": "Dataset",
                        "help": "数据输出",
                        "required": True,
                    },
                ],
            )
            session.add(component8)
            session.flush()
            LOG.info("component {}  created ! ".format(component8.name))

            # TF版本 VGG16算法
            component9 = ComponentModel(
                no="10",
                name="VGG16算法(TF)",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Algorithm,
                status=ComponentStatusEnum.Enable,
                description="内置的TensorFlow VGG算法组件, 用以对模型进行训练",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="2",
                first_category_id="3",
                second_category_id="8",
                path="precode/components/tf_algorithm_vgg.py",
                run_params=[
                    {
                        "name": "class_num",
                        "index": 1,
                        "default": 2,
                        "help": "分类数量",
                        "required": False,
                        "field": "input",
                    }
                ],
                input_params=[],
                output_params=[
                    {
                        "name": "output_net",
                        "index": 1,
                        "type": "Net",
                        "help": "算法模型网络输出",
                        "required": True,
                    },
                ],
            )
            session.add(component9)
            session.flush()
            LOG.info("component {}  created ! ".format(component9.name))

            # TF训练组件
            component10 = ComponentModel(
                no="11",
                name="图像分类训练(TF)",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Train,
                status=ComponentStatusEnum.Enable,
                description="计算机视觉图像分类TensorFlow训练组件，输入epochs确定训练轮数",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="2",
                first_category_id="4",
                second_category_id="6",
                path="precode/components/tf_train.py",
                run_params=[
                    {
                        "name": "epochs",
                        "type": "String",
                        "default": 3,
                        "value": "",
                        "help": "训练轮数",
                        "required": False,
                        "field": "input",
                    }
                ],
                input_params=[
                    {
                        "name": "algorithm_net",
                        "index": 1,
                        "type": "Net",
                        "help": "算法网络输入",
                        "required": True,
                    },
                    {
                        "name": "dataset_train",
                        "index": 2,
                        "type": "Dataset",
                        "help": "训练数据集",
                        "required": True,
                    },
                ],
                output_params=[
                    {
                        "name": "model_out",
                        "type": "Model",
                        "help": "训练模型输出",
                        "required": True,
                    },
                ],
            )
            session.add(component10)
            session.flush()
            LOG.info("component {}  created ! ".format(component10.name))

            # TF验证组件
            component11 = ComponentModel(
                no="12",
                name="图像分类验证(TF)",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Validation,
                status=ComponentStatusEnum.Enable,
                description="计算机视觉图像分类验证组件",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="2",
                first_category_id="5",
                second_category_id="13",
                path="precode/components/tf_validation.py",
                run_params=[],
                input_params=[
                    {
                        "name": "dataset_in",
                        "index": 1,
                        "type": "Dataset",
                        "help": "验证数据集",
                        "required": True,
                    },
                    {
                        "name": "model_in",
                        "index": 2,
                        "type": "Model",
                        "help": "训练模型",
                        "required": True,
                    },
                ],
                output_params=[],
            )
            session.add(component11)
            session.flush()
            LOG.info("component {}  created ! ".format(component11.name))

            # yolov5算法组件
            component12 = ComponentModel(
                no="13",
                name="yolov5算法组件",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Algorithm,
                status=ComponentStatusEnum.Enable,
                description="pytorch框架下的yolov5算法组件",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="3",
                second_category_id="9",
                path="precode/yolov5-demo/model_test.py",
                run_params=[],
                input_params=[],
                output_params=[
                    {
                        "name": "output_net1",
                        "index": 1,
                        "type": "Net",
                        "help": "算法模型网络输出1",
                        "required": True,
                    },
                    {
                        "name": "output_net2",
                        "index": 2,
                        "type": "Net",
                        "help": "算法模型网络输出2",
                        "required": True,
                    },
                    {
                        "name": "output_ckpt",
                        "index": 3,
                        "type": "Net",
                        "help": "模型检查点输出",
                        "required": True,
                    },
                    {
                        "name": "output_csd",
                        "index": 4,
                        "type": "dict",
                        "help": "模型预训练权重文件输出",
                        "required": True,
                    },
                ],
            )
            session.add(component12)
            session.flush()
            LOG.info("component {}  created ! ".format(component12.name))

            # yolov5数据加载组件
            component13 = ComponentModel(
                no="14",
                name="yolov5数据加载组件",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.DataSet,
                status=ComponentStatusEnum.Enable,
                description="pytorch框架下的yolov5数据加载组件",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="2",
                second_category_id="12",
                path="precode/yolov5-demo/dataset_loader.py",
                run_params=[],
                input_params=[
                    {
                        "name": "yolov5_algorithm_net",
                        "index": 1,
                        "type": "Net",
                        "help": "算法网络输入1",
                        "required": True,
                    },
                    {
                        "name": "trainSet_in",
                        "index": 2,
                        "type": "Dataset",
                        "help": "训练集路径输入",
                        "required": True,
                    },
                    {
                        "name": "valSet_in",
                        "index": 3,
                        "type": "Dataset",
                        "help": "验证集路径输入",
                        "required": True,
                    },
                ],
                output_params=[
                    {
                        "name": "dataset",
                        "index": 1,
                        "type": "Dataset",
                        "help": "完整数据集",
                        "required": True,
                    },
                    {
                        "name": "train_loader",
                        "index": 2,
                        "type": "Dataset",
                        "help": "训练集",
                        "required": True,
                    },
                    {
                        "name": "val_loader",
                        "index": 3,
                        "type": "Dataset",
                        "help": "验证集",
                        "required": True,
                    },
                ],
            )
            session.add(component13)
            session.flush()
            LOG.info("component {}  created ! ".format(component13.name))

            # yolov5训练组件
            component14 = ComponentModel(
                no="15",
                name="yolov5训练组件",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Train,
                status=ComponentStatusEnum.Enable,
                description="pytorch框架下的yolov5训练组件",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="4",
                second_category_id="7",
                path="precode/yolov5-demo/train_test.py",
                run_params=[
                    {
                        "name": "epochs",
                        "type": "String",
                        "default": 5,
                        "value": "",
                        "help": "训练轮数",
                        "required": False,
                        "field": "input",
                    }
                ],
                input_params=[
                    {
                        "name": "model_in",
                        "index": 1,
                        "type": "Net",
                        "help": "算法网络输入2",
                        "required": True,
                    },
                    {
                        "name": "trainset_in",
                        "index": 2,
                        "type": "Dataset",
                        "help": "训练集",
                        "required": True,
                    },
                    {
                        "name": "valset_in",
                        "index": 3,
                        "type": "Dataset",
                        "help": "验证集",
                        "required": True,
                    },
                    {
                        "name": "ckpt_in",
                        "index": 4,
                        "type": "Net",
                        "help": "模型检查点",
                        "required": True,
                    },
                    {
                        "name": "csd_in",
                        "index": 5,
                        "type": "dict",
                        "help": "模型权重",
                        "required": True,
                    },
                    {
                        "name": "dataset_in",
                        "index": 6,
                        "type": "Dataset",
                        "help": "完整数据集",
                        "required": True,
                    },
                ],
                output_params=[
                    {
                        "name": "model_out",
                        "index": 1,
                        "type": "Model",
                        "help": "yolov5训练模型输出路径",
                        "required": True,
                    }
                ],
            )
            session.add(component14)
            session.flush()
            LOG.info("component {}  created ! ".format(component14.name))

            # yolov5测试组件
            component15 = ComponentModel(
                no="16",
                name="yolov5测试组件",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.Validation,
                status=ComponentStatusEnum.Enable,
                description="pytorch框架下的yolov5测试组件",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="5",
                second_category_id="14",
                path="precode/yolov5-demo/detect.py",
                run_params=[],
                input_params=[
                    {
                        "name": "model_in",
                        "index": 1,
                        "type": "Model",
                        "help": "训练模型路径",
                        "required": True,
                    },
                    {
                        "name": "testSet_in",
                        "index": 2,
                        "type": "Dataset",
                        "help": "测试集路径输入",
                        "required": True,
                    },
                ],
                output_params=[],
            )
            session.add(component15)
            session.flush()
            LOG.info("component {}  created ! ".format(component15.name))

            # yolov5数据导入组件
            component16 = ComponentModel(
                no="17",
                name="yolov5数据导入组件",
                source=ComponentSourceEnum.BuildIn,
                type=ComponentTypeEnum.DataSet,
                status=ComponentStatusEnum.Enable,
                description="pytorch框架下的yolov5数据导入组件",
                is_only_one=True,
                version="v1.0",
                is_public=PublicEnum.Public,
                framework_id="1",
                first_category_id="2",
                second_category_id="10",
                path="precode/yolov5-demo/data_import.py",
                run_params=[
                    {
                        "name": "yolov5_dataset_import",
                        "index": 1,
                        "type": "Dataset",
                        "help": "设置数据集路径",
                        "field": "select",
                        "default": {},
                        "value": {},
                        "required": True,
                    },
                ],
                input_params=[],
                output_params=[
                    {
                        "name": "train_path",
                        "index": 1,
                        "type": "Dataset",
                        "help": "训练集路径输出",
                        "required": True,
                    },
                    {
                        "name": "val_path",
                        "index": 2,
                        "type": "Dataset",
                        "help": "验证集路径输出",
                        "required": True,
                    },
                    {
                        "name": "test_path",
                        "index": 3,
                        "type": "Dataset",
                        "help": "测试集路径输出",
                        "required": True,
                    },
                ],
            )
            session.add(component16)
            session.flush()
            LOG.info("component {}  created ! ".format(component16.name))
