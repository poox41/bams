# -*- coding: utf-8 -*-

"""
@Author  : yuanyu.jiang
@FileName: service.py
@Software: PyCharm
@Time    : 2022/2/11 9:59 上午
"""
import logging

from sqlalchemy import desc

from app.ai_frameworks.models import Frameworks, FrameworkType
from app.storage.database import sqlalchemy_session
from app.config.common import config
from app.utils.api_exception import NotFoundException
from flask_babel import lazy_gettext as gettext

LOG = logging.getLogger(__name__)


def init_ai_frameworks_default():
    with sqlalchemy_session() as session:
        frameworks = session.query(Frameworks).filter().all()
        if not frameworks:
            framework1 = Frameworks(
                id="1",
                name="PyTorch-1.10.0",
                parameter={
                    "gpu_image": config.REGISTRY + "dap_pytorch_1.10.0:gpu",
                    "node_affinity": "False",
                    "container_port": [8888],
                    "container_code_dir": "/code",
                    "command": ["/run_jupyter.sh"],
                    "args": [
                        "--allow-root",
                        "--ip=0.0.0.0",
                        "--NotebookApp.token={{TOKEN}}",
                        "--NotebookApp.notebook_dir=" + config.NOTEBOOK_DIR + "",
                        "--NotebookApp.allow_origin='*'",
                        "--NotebookApp.quit_button=False",
                        "--NotebookApp.disable_check_xsrf=True",
                        "--NotebookApp.base_url={{BASE_URL}}",
                    ],
                    "cpu_image": config.REGISTRY + "dap_pytorch_1.10.0:cpu",
                },
                description="PyTorch是使用GPU和CPU优化的深度学习张量库",
                command="python train.py",
                frame_type=FrameworkType.PyTorch,
            )
            session.add(framework1)
            session.flush()
            LOG.info("framework {}  created ! ".format(framework1.name))

            framework2 = Frameworks(
                id="2",
                name="TensorFlow-2.7.1",
                parameter={
                    "gpu_image": config.REGISTRY + "dap_tensorflow_2.7.1:gpu",
                    "node_affinity": "False",
                    "container_port": [8888],
                    "container_code_dir": "/code",
                    "command": ["/run_jupyter.sh"],
                    "args": [
                        "--allow-root",
                        "--ip=0.0.0.0",
                        "--NotebookApp.token={{TOKEN}}",
                        "--NotebookApp.notebook_dir=" + config.NOTEBOOK_DIR + "",
                        "--NotebookApp.allow_origin='*'",
                        "--NotebookApp.quit_button=False",
                        "--NotebookApp.disable_check_xsrf=True",
                        "--NotebookApp.base_url={{BASE_URL}}",
                    ],
                    "cpu_image": config.REGISTRY + "dap_tensorflow_2.7.1:cpu",
                },
                description="TensorFlow是一个采用数据流图(data flow graphs),用于数值计算的开源软件库",
                command="python train.py",
                frame_type=FrameworkType.TensorFlow,
            )
            session.add(framework2)
            session.flush()
            LOG.info("framework {}  created ! ".format(framework2.name))


def list_ai_frameworks():
    """ai框架列表"""
    with sqlalchemy_session() as session:
        frameworks = session.query(Frameworks).filter().order_by(desc(Frameworks.id)).all()
        return frameworks


def get_framework_by_id(framework_id):
    """通过id获取框架"""
    with sqlalchemy_session() as session:
        q = session.query(Frameworks).filter(Frameworks.id == framework_id).first()
        if not q:
            raise NotFoundException(gettext("not found framework {}").format(q.id))
        return q
