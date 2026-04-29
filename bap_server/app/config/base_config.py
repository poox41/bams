#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/22 下午12:56
"""
import os


def str2bool(v):
    if v is None or isinstance(v, bool):
        return v
    return v.lower() in ("yes", "true", "t", "1")


def str2int(v):
    if v is None:
        return v
    if v is '':
        return None
    return int(v)


def str2float(v):
    if v is None:
        return v
    return int(v)


MAIN_DIRECTORY = os.path.dirname(os.path.dirname(__file__))


def get_full_path(*path):
    return os.path.abspath(os.path.join(MAIN_DIRECTORY, *path))


class Base():
    # ------------------- need config ---------------------
    DATABASE_MYSQL_URL = os.getenv("DATABASE_MYSQL_URL", "root:dangerous@192.168.101.6:3306/dap-pro")

    # ------------------- option ---------------------
    CONFIG_NAME = 'BASE'
    DEBUG_MODEL = False
    MAIN_DIRECTORY = MAIN_DIRECTORY
    PROD = str2bool(os.getenv('PROD', "True"))
    SERVICE_NAME = os.getenv('SERVICE_NAME', "csp_controller")
    # ALL,WORKER,CONTROLLER
    RUN_MODEL = os.getenv('RUN_MODEL', "ALL")
    TZ = os.getenv('TZ', "Asia/Shanghai")
    MAX_POOL_WORKER = str2int(os.getenv("MAX_POOL_WORKER", 10))
    SENTRY_KEY = os.getenv('SENTRY_KEY', "")
    TRACER = str2bool(os.getenv('TRACER', True))
    TRACER_REQUEST = str2bool(os.getenv('TRACER_REQUEST', True)) and TRACER
    TRACER_REQUEST_CALL = str2bool(os.getenv('TRACER_REQUEST_CALL', True)) and TRACER
    TRACER_ORM = str2bool(os.getenv('TRACER_ORM', False)) and TRACER
    TRACER_ORM_QUERY = str2bool(os.getenv('TRACER_ORM_QUERY', False)) and TRACER
    TRACER_REPORTING_URL = os.getenv('TRACER_REPORTING_URL', "localhost:6831")
    TRACER_REPORTING_HOST = os.getenv('TRACER_REPORTING_HOST', "localhost:6831")
    TRACER_REPORTING_PORT = str2int(os.getenv('TRACER_REPORTING_PORT', "6831"))
    if TRACER_REPORTING_URL:
        TRACER_REPORTING_HOST, TRACER_REPORTING_PORT = TRACER_REPORTING_URL.split(':')
    # 'sampler': {'type': 'const', 'param': 1, }
    # type: const/ratelimiting/probabilistic
    TRACER_REPORTING_SAMPLER = os.getenv('TRACER_REPORTING_SAMPLER', "const")
    # param: (0,1.0)
    TRACER_REPORTING_PAEAM = str2int(os.getenv('TRACER_REPORTING_PAEAM', "1"))

    TOKEN_SECRET_KEY = os.getenv("TOKEN_SECRET_KEY", "31e37738-559a-47f3-8b16-5fa27a2ed410")
    ADAPTER_TOKEN_SECRET_KEY = os.getenv("ADAPTER_TOKEN_SECRET_KEY", "6e355fce-15bc-4892-be47-2b4e8c8dd64e")
    # db
    DATABASE_URL = os.getenv("DATABASE_URL", f"mysql+pymysql://{DATABASE_MYSQL_URL}?charset=utf8mb4")
    SHOW_SQL = str2bool(os.getenv('SHOW_SQL', "False"))
    DB_MIGRATION = str2bool(os.getenv('DB_MIGRATION', "false"))
    DATABASE_URL_ENCODING = os.getenv('DATABASE_URL_ENCODING', "utf8mb4")

    PLATFORM_HOST = os.getenv("PLATFORM_HOST", "http://dsp-controller:8000")

    DAP_SYSTEM_HOST = os.getenv("DAP_SYSTEM_HOST", "10.50.120.5:38449")

    STATIC_DIR = os.getenv("STATIC_DIR", "/usr/local/bin/static")
    I18N_DIR = os.getenv("I18N_DIR", get_full_path(STATIC_DIR, "i18n"))
    # zh_CN/en
    I18N_DEFAULT_LOCALE = os.getenv("I18N_DIR", get_full_path(STATIC_DIR, "zh_CN"))
    ALEMBIC_CONFIG = os.getenv("ALEMBIC_CONFIG", get_full_path(STATIC_DIR, "config/alembic.ini"))
    ALEMBIC_SCRIPT_LOCATION = os.getenv("ALEMBIC_SCRIPT_LOCATION", get_full_path(STATIC_DIR, "../migration"))
    # k8s的一些配置
    K8S_MASTER_IP = os.getenv("K8S_MASTER_IP", "192.168.130.30")
    K8S_VERSION = os.getenv("K8S_VERSION", "1.10")
    K8S_URL = os.getenv("K8S_URL", "")
    K8S_CONFIG_FILE = os.getenv("K8S_CONFIG_FILE", STATIC_DIR + "/config/k8s_config")
    K8S_PORT_RANGE = os.getenv("K8S_PORT_RANGE", "30000-32000")  # 不同端口段之间用 ' , '分割，如果是单个端口比如 31000 就写31000-31000
    DEPLOYMENT_TEMPLATE = os.getenv("DEPLOYMENT_TEMPLATE", STATIC_DIR + "/templates/kubernetes/deployment.yaml")
    REGISTRY = os.getenv("REGISTRY", "daocloud.io/daocloud/")

    # 删除文件是否真删除
    REAL_DELETE_FILE = True if os.getenv("REAL_DELETE_FILE") else False

    # 支持文件存储类型
    DATA_STORAGE = os.getenv("DATA_STORAGE", "NFS")  # HDFS和本地挂载的共享存储目录
    DATA_STORAGE_PATH = os.getenv("DATA_STORAGE_PATH", "/nfs/dap/data")
    # 平台内置文件存放路径
    DATA_STORAGE_PRESET_PATH = os.getenv("DATA_STORAGE_PRESET_PATH", "/nfs/dap/data/.dap")

    # 公共文件区域目录名称
    PUBLIC_AREA = os.getenv("PUBLIC_AREA", "/public")
    # 算法工作台yaml路径
    ALGORITHM_WORKBENCH_YAML = os.getenv("ALGORITHM_WORKBENCH_YAML",
                                         STATIC_DIR + '/templates/kubernetes/algorithm_workbench.yaml')
    FRAMEWORKS_DIR = os.getenv("FRAMEWORKS_DIR", STATIC_DIR + "/frameworks")
    COMPRESS_TOOL_DIR = os.getenv("COMPRESS_TOOL_DIR", STATIC_DIR + "/compress")

    # ETCD
    ETCD_URL = os.getenv('ETCD_URL', 'etcd://127.0.0.1:22379')
    CLIENT_CERTIFICATION_PATH = os.getenv('CLIENT_CERTIFICATION_PATH', '/etc/ssl/private/client/client-cert.pem')
    CLIENT_PRIVATE_KEY_PATH = os.getenv('CLIENT_PRIVATE_KEY_PATH', '/etc/ssl/private/client/client-key.pem')
    CLIENT_CERTIFICATION_CA_PATH = os.getenv('CLIENT_CERTIFICATION_CA_PATH', '/etc/ssl/private/client/ca.pem')
    CLIENT_CERT_AUTH = str2bool(os.getenv("CLIENT_CERT_AUTH", False))
    CLIENT_CERT_AUTH_CONFIG = ((CLIENT_CERTIFICATION_PATH, CLIENT_PRIVATE_KEY_PATH), CLIENT_CERTIFICATION_CA_PATH)
    # nginx的一些配置
    NGINX_CONFIG_PATH = os.getenv("NGINX_CONFIG_PATH", "/etc/nginx/conf.d/default.conf")
    NGINX_CONFIG_TEMPLATE_FILE = os.getenv("NGINX_CONFIG_TEMPLATE_FILE", STATIC_DIR + "/templates/nginx/nginx.conf")
    RELOAD_NGINX_COMMAND = os.getenv("RELOAD_NGINX_COMMAND", "nginx -s reload")
    NGINX_RELOAD_MAXIMUM_INTERVAL_TIME = os.getenv("NGINX_RELOAD_MAXIMUM_INTERVAL_TIME", 3600)
    # 应用的前后台端口
    API_BACKEND_PORT = os.getenv("API_BACKEND_PORT", 8000)
    UI_PORT = os.getenv("UI_PORT", 8081)

    # 路由模式，生产环境有nginx默认为ROUTE
    ROUTE_MODEL = os.getenv("ROUTE_MODEL", "ROUTE")
    # 训练文件存储路径
    TRAIN_DATA_PATH = os.getenv("TRAIN_DATA_PATH", DATA_STORAGE_PATH)
    TRAIN_DATA_DOWNLOAD_PATH = os.getenv("TRAIN_DATA_DOWNLOAD_PATH", DATA_STORAGE_PATH + "/train")
    # 数据集存储
    DATASET_STORAGE = os.getenv("DATASET_STORAGE", DATA_STORAGE_PATH + "/dataset")
    UNSTRUCTURED_DATA_PATH = os.getenv("UNSTRUCTURED_DATA_PATH", DATASET_STORAGE + "/unstructured")
    # 算法版本zip包存储路径
    ALGORITHM_VERSION_ZIP_DIR = os.getenv("ALGORITHM_VERSION_ZIP_DIR", "download/version/")
    # 静态目录下载链接前缀
    REQUEST_STATIC_URL_PATH = '/v1/static'
    # 预置代码的目录
    PRECODE_DIR = os.getenv("PRECODE_DIR", STATIC_DIR + "/precode")
    # 预置图片增强代码模版
    IMG_ENHANCEMENT_CODE_DIR = os.getenv("IMG_ENHANCEMENT_CODE_DIR", get_full_path(STATIC_DIR, "templates/image_enhancement"))
    # 预置视频抽帧代码模版
    IMG_VIDEOFRAME_CODE_DIR = os.getenv("IMG_ENHANCEMENT_CODE_DIR", get_full_path(STATIC_DIR, "templates/video_frame"))
    # 是否使用jupyterlab
    USE_JUPYTERLAB = str2bool(os.getenv("USE_JUPYTERLAB", "True"))

    # Prometheus IP:Port
    PROMETHEUS_API = os.getenv("PROMETHEUS_API", "101.91.215.161:9090")
    # Assess
    BASE_PRICE = os.getenv("BASE_PRICE", "5000")
    UNIT_PRICE = os.getenv("UNIT_PRICE", "0.35")
    ASSESS_STORAGE_PATH = os.getenv("ASSESS_STORAGE_PATH", DATA_STORAGE_PATH + "/assess")
    # 是否GPU环境
    GPU_ENV = str2bool(os.getenv("GPU_ENV", "False"))
    HARDWARD_TYPE = os.getenv("HARDWARD_TYPE", "hardware-type: NVIDIAGPU")
    # dap manager server address
    DAP_MANAGER_SERVER_ADDRESS = os.getenv("DAP_MANAGER_SERVER_ADDRESS", "192.168.130.11:8088")
    GPU_SHARE_MEMORY_DEFAULT_SIZE = os.getenv("GPU_SHARE_MEMORY_DEFAULT_SIZE", 3)
    CPU_IMAGE = os.getenv("CPU_IMAGE", "dap_tensorflow:cpu")
    CPU_ALGORITHM_IMAGE = os.getenv("CPU_ALGORITHM_IMAGE", "dap_tensorflow:latest")

    TEMP_IMG_DIR = os.getenv("TEMP_IMG_DIR", "/temp")
    DATASET_DIR = os.getenv("DATASET_DIR", "/dataset")
    MODEL_REPO_PATH = os.getenv("MODEL_REPO_PATH", "/modelrepo")
    MODEL_COMPRESS_PATH = os.getenv("MODEL_COMPRESS_PATH", "/model_compress")
    ALGORITHM_WORKSPACE_PATH = os.getenv("MODEL_REPO_PATH", "/workspace/algorithm")
    COMPRESS_WORKSPACE_PATH = os.getenv("MODEL_COMPRESS_PATH", "/workspace/compress")
    UPLOAD_PATH = os.getenv("UPLOAD_PATH", DATA_STORAGE_PATH + "/tmp")
    OCR_URL = os.getenv("OCR_URL", "http://192.168.130.30:8085")
    DENSENET_INDEX_PATH = os.getenv("DENSENET_INDEX_PATH", STATIC_DIR + "/char_std_5990.txt")
    TRAIN_SYNC_INTERVAL = str2int(os.getenv("TRAIN_SYNC_INTERVAL", "5"))
    # ,分割四个参数分别是ps的rquest cpu, memory和 limit cpu,memory,worker的request cpu,memory
    DEFAULT_RESOURCE_SIZE = os.getenv("DEFAULT_RESOURCE_SIZE", "0.5,1000,0.5,1000,0.1,200")
    # tensorboard四个参数分别是rquest cpu, memory和 limit cpu,memory,
    TB_DEFAULT_RESOURCE_SIZE = os.getenv("TB_DEFAULT_RESOURCE_SIZE", "0.25,0.5,0.75,1.5")

    # serving
    SERVING_IMAGE = os.getenv("SERVING_IMAGE", REGISTRY + "tensorflow/serving:v1.13.0")
    SERVING_CONTAINER_PORT = os.getenv("SERVING_CONTAINER_PORT", "8501")
    SERVING_PROXY_PREFIX = os.getenv("SERVING_PROXY_PREFIX", "serving")
    SERVING_SYNC_INTERVAL = str2int(os.getenv("SERVING_SYNC_INTERVAL", 15))

    # torch-serve
    TORCH_REGISTRY = os.getenv("TORCH_REGISTRY", REGISTRY)
    TORCHSERVE_IMAGE = os.getenv("TORCHSERVE_IMAGE", TORCH_REGISTRY + "torchserve:cpu")
    TORCHSERVE_GPU_IMAGE = os.getenv("TORCHSERVE_GPU_IMAGE", TORCH_REGISTRY + "torchserve:gpu")
    TORCHSERVE_CONTAINER_PORT = os.getenv("TORCHSERVE_CONTAINER_PORT", "8080")

    ALGORITHM_SYNC_INTERVAL = str2int(os.getenv("ALGORITHM_SYNC_INTERVAL", 15))
    # notebook_dir
    NOTEBOOK_DIR = os.getenv("NOTEBOOK_DIR", "/workspace")
    # 数据工作区 dir
    DATAWORKSPACE_AREA = "/data_workspace"

    RESOURCE_QUOTA_NAME = os.getenv("RESOURCE_QUOTA_NAME", "dap-resourcequota")
    # file-manager
    FILE_MANAGER_IMAGE = os.getenv("FILE_MANAGER_IMAGE", TORCH_REGISTRY + "filemanager:2.0")
    # file_manager四个参数分别是rquest cpu, memory和 limit cpu,memory,
    FILE_MANAGER_RESOURCE = os.getenv("FILE_MANAGER_RESOURCE", "0.25,0.5,0.25,0.5")
    FILE_MANAGER_CONTAINER_PORT = str2int(os.getenv("FILE_MANAGER_CONTAINER_PORT", 8080))
    FILE_MANAGER_PROXY_PREFIX = os.getenv("FILE_MANAGER_PROXY_PREFIX", "filemanager_")

    DEFAULT_PERMISSIONS = os.getenv("DEFAULT_PERMISSIONS", STATIC_DIR + "/files/permission/permission_default.yml")

    RETURN_SQL = str2bool(os.getenv("RETURN_SQL", "False"))
    # 组件模板代码存放路径
    COMPONENTS_BASE_PATH = os.getenv("COMPONENTS_PATH", DATA_STORAGE_PATH + "/components")
    # 算法代码模板代码存放路径
    CODE_TEMPLATE_BASE_PATH = os.getenv("CODE_TEMPLATES_PATH", DATA_STORAGE_PATH + "/templates")
    # 预训练模型存放位置
    PRETRAIN_MODEL_PATH = os.getenv("PRETRAIN_MODEL_PATH", DATA_STORAGE_PRESET_PATH + "/pretrain-models")
    # DAP调度服务BaseUrl
    DAP_SCHEDULE_BASE_URL = os.getenv("DAP_SCHEDULE_BASE_URL", "http://dap-scheduler:8080")
    DAP_DAPSERVER_URL = os.getenv("DAP_DAPSERVER_URL", "http://dap-server:8081")

    # 用户token最长有效时间
    MAX_EXPIRED_TIME = os.getenv("MAX_EXPIRED_TIME", 60 * 60 * 12)
    # 用户token自动续期最长有效时间
    MAX_RENEWAL_TIME = os.getenv("MAX_RENEWAL_TIME", 60 * 60 * 2)
    # 更新旧租户用户到改造后的租户系统
    UPDATE_ORGANIZATION_USERS = os.getenv("UPDATE_ORGANIZATION_USERS", True)

    # KEYCLOAK的BASEUrl
    KEYCLOAK_BASE_URL = os.getenv("KEYCLOAK_BASE_URL", "http://10.70.12.11:38127")
    KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID", "dap-server")
    KEYCLOAK_REALMS = os.getenv("KEYCLOAK_REALMS", "dap-dev")
    KEYCLOAK_CLIENT_SECRET = os.getenv("KEYCLOAK_CLIENT_SECRET", "gvQFJilrHs2dzDBXYpogq0BGkVlm7frq")

    # 查询dce创建的limitRange和quota的重试设置
    QUERY_DEC_RESOURCE_MAX_RETRY_TIMES = os.getenv("QUERY_DEC_RESOURCE_MAX_RETRY_TIMES", 5)
    QUERY_DEC_RESOURCE_SLEEP_TIME = os.getenv("QUERY_DEC_RESOURCE_SLEEP_TIME", 10)

    # Token是否永久生效
    TOKEN_FOREVER = str2bool(os.getenv("TOKEN_FOREVER", False))

    # voc2017算法根目录地址
    VOC2017_ROOT_DIR = os.getenv("VOC2017_ROOT_DIR", "VOC2017")

    # dap接入idaas,用户租户同步token
    OPEN_API_DEFAULT_TOKEN = os.getenv("OPEN_API_DEFAULT_TOKEN", "NDU4M@0ExMjMyMUQ5MkEzODE1.MTAzRTkzMEFERTg0MUQ=")

    # idass token校验地址
    HOLLY_AUTH_BASE_URL = os.getenv("HOLLY_AUTH_BASE_URL",
                                    "http://login-holli-iam-hollysys-default.xmcs-cloud.ieccloud.hollicube.com")
