import json
import logging
import os
import random
import re
from typing import List
import pystache
import yaml
from flask_babel import lazy_gettext as gettext
from kubernetes import client, config as k8config
from kubernetes.client import *
from kubernetes.client.rest import ApiException
from kubernetes import utils as kubernetes_utils

from app.config.common import config
from app.k8s_client.models import Port
from app.storage.database import sqlalchemy_session
from app.utils.api_exception import ConflictException, NotFoundException, InternalServerError, BadRequestException

LOG = logging.getLogger(__name__)
K8S_CLIENT = None

K8S_URL = config.K8S_URL
K8S_CONFIG_FILE = config.K8S_CONFIG_FILE
K8S_PORT_RANGE = config.K8S_PORT_RANGE
template_str = open(config.DEPLOYMENT_TEMPLATE).read()
ETCD_PORT_PATH = "/dap/port/"


class K8sClient:
    SUCCESS = "SUCCESS"
    FAIL = "FAIL"
    template = {}

    def __init__(self):
        if os.path.exists("/var/run/secrets/kubernetes.io/serviceaccount/ca.crt") and os.path.exists(
            "/var/run/secrets/kubernetes.io/serviceaccount/token"
        ):
            k8config.load_incluster_config()  # 在k8环境里面运行的配置
        else:
            k8config.load_kube_config(K8S_CONFIG_FILE)  # 在k8环境外运行的配置

        self.v1 = client.CoreV1Api()
        self.client = client.ApiClient()
        self.v1api = client.AppsV1Api()
        self.rbacAuthorizationV1Api = client.RbacAuthorizationV1Api()
        self.RbacAuthorizationV1beta1Api = client.RbacAuthorizationV1beta1Api()
        self.batchV1Api = client.BatchV1Api
        self.SchedulingV1alpha1Api = client.SchedulingV1alpha1Api()
        self.SchedulingApi = client.SchedulingApi()
        self.SchedulingV1Api = client.SchedulingV1Api()
        self.SchedulingV1beta1Api = client.SchedulingV1beta1Api()


def k8s_client():
    global K8S_CLIENT
    if not K8S_CLIENT:
        K8S_CLIENT = K8sClient()
    return K8S_CLIENT


def create_from_yaml(yaml_file_or_str, namespace="default", allow_conflict=False):
    if isinstance(yaml_file_or_str, str):
        yml_objects = yaml.load_all(yaml_file_or_str)
    elif isinstance(yaml_file_or_str, list):
        yml_objects = []
        for yaml_str in yaml_file_or_str:
            for yml_object in yaml.load_all(yaml_str):
                yml_objects.append(yml_object)
    else:
        LOG.error("unkonw yaml: %s", yaml_file_or_str)
        raise NotFoundException(gettext("can not find yaml with {}").format(yaml_file_or_str))

    for yml_object in yml_objects:
        group, _, version = yml_object["apiVersion"].partition("/")
        if version == "":
            version = group
            group = "core"
        # Take care for the case e.g. api_type is "apiextensions.k8s.io"
        # Only replace the last instance
        group = "".join(group.rsplit(".k8s.io", 1))
        fcn_to_call = "{0}{1}Api".format(group.capitalize(), version.capitalize())
        k8s_api = getattr(client, fcn_to_call)(k8s_client().client)
        # Replace CamelCased action_type into snake_case
        kind = yml_object["kind"]
        kind = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", kind)
        kind = re.sub("([a-z0-9])([A-Z])", r"\1_\2", kind).lower()
        # Decide which namespace we are going to put the object in,
        # if any
        if "namespace" in yml_object["metadata"]:
            namespace = yml_object["metadata"]["namespace"]
        try:
            # Expect the user to create namespaced objects more often
            if hasattr(k8s_api, "create_namespaced_{0}".format(kind)):
                resp = getattr(k8s_api, "create_namespaced_{0}".format(kind))(body=yml_object, namespace=namespace)
            else:
                resp = getattr(k8s_api, "create_{0}".format(kind))(body=yml_object)
            LOG.info("{}/{} created. status='{}'".format(kind, yml_object["metadata"]["name"], str(resp)))
        except ApiException as e:
            if allow_conflict and json.loads(e.body)["code"] == 409:
                LOG.info("{}/{} existed. :'{}'".format(kind, yml_object["metadata"]["name"], str(e)))
            else:
                # create failed ,try delete
                try:
                    delete_from_yaml(yaml_file_or_str, namespace, True)
                except:
                    LOG.warning("try delete %s %s fail", namespace, yaml_file_or_str)
                raise e
    return k8s_api


def get_pod_by_label(label_name, label_value, namespace="default", multiple=True):
    results = []
    try:
        pods = k8s_client().v1.list_namespaced_pod(namespace=namespace, label_selector=f"{label_name}={label_value}")
    except Exception as e:
        LOG.exception("get pod by deployment name error: %s", e)
        raise NotFoundException("get pod not found by {}:{} in {}".format(label_name, label_value, namespace))
    # for pod in pods.items:
    #     labels = pod.metadata.labels
    #     if labels and label_name in labels.keys() and labels[label_name] == label_value:
    #         if multiple:
    #             results.append(pod)
    #         else:
    #             return pod
    # if not results:
    #     return None
    return pods.items


def get_from_yaml(yaml_file_or_str, namespace="default", allow_not_find=False):
    result = []
    if isinstance(yaml_file_or_str, str):
        yml_objects = yaml.load_all(yaml_file_or_str)
    elif isinstance(yaml_file_or_str, list):
        yml_objects = []
        for yaml_str in yaml_file_or_str:
            for yml_object in yaml.load_all(yaml_str):
                yml_objects.append(yml_object)
    else:
        LOG.error("unkonw yaml: %s", yaml_file_or_str)
        raise NotFoundException(gettext("can not find yaml with {}").format(yaml_file_or_str))

    for yml_object in yml_objects:
        group, _, version = yml_object["apiVersion"].partition("/")
        if version == "":
            version = group
            group = "core"
        # Take care for the case e.g. api_type is "apiextensions.k8s.io"
        # Only replace the last instance
        group = "".join(group.rsplit(".k8s.io", 1))
        fcn_to_call = "{0}{1}Api".format(group.capitalize(), version.capitalize())
        k8s_api = getattr(client, fcn_to_call)(k8s_client().client)
        # Replace CamelCased action_type into snake_case
        kind = yml_object["kind"]
        kind = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", kind)
        kind = re.sub("([a-z0-9])([A-Z])", r"\1_\2", kind).lower()
        # Decide which namespace we are going to put the object in,
        # if any
        if "namespace" in yml_object["metadata"]:
            namespace = yml_object["metadata"]["namespace"]
        try:
            # Expect the user to create namespaced objects more often
            if hasattr(k8s_api, "read_namespaced_{0}".format(kind)):
                resp = getattr(k8s_api, "read_namespaced_{0}".format(kind))(
                    name=yml_object["metadata"]["name"], namespace=namespace
                )
            else:
                resp = getattr(k8s_api, "read_{0}".format(kind))(name=yml_object["metadata"]["name"])

            LOG.info("{}/{} get. status='{}'".format(kind, yml_object["metadata"]["name"], str(resp.status)))
        except ApiException as e:
            if allow_not_find and json.loads(e.body)["code"] == 404:
                LOG.info("{}/{} get. code='{}'".format(kind, yml_object["metadata"]["name"], str(e)))
            else:
                raise e
        result.append(resp)
    return result


def delete_from_yaml(yaml_file_or_str, namespace="default", allow_not_find=False):
    if isinstance(yaml_file_or_str, str):
        yml_objects = yaml.load_all(yaml_file_or_str)
    elif isinstance(yaml_file_or_str, list):
        yml_objects = []
        for yaml_str in yaml_file_or_str:
            for yml_object in yaml.load_all(yaml_str):
                yml_objects.append(yml_object)
    else:
        LOG.error("unkonw yaml: %s", yaml_file_or_str)
        raise NotFoundException(gettext("can not find yaml with {}").format(yaml_file_or_str))

    for yml_object in yml_objects:
        group, _, version = yml_object["apiVersion"].partition("/")
        if version == "":
            version = group
            group = "core"
        # Take care for the case e.g. api_type is "apiextensions.k8s.io"
        # Only replace the last instance
        group = "".join(group.rsplit(".k8s.io", 1))
        fcn_to_call = "{0}{1}Api".format(group.capitalize(), version.capitalize())
        k8s_api = getattr(client, fcn_to_call)(k8s_client().client)
        # Replace CamelCased action_type into snake_case
        kind = yml_object["kind"]
        kind = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", kind)
        kind = re.sub("([a-z0-9])([A-Z])", r"\1_\2", kind).lower()
        # Decide which namespace we are going to put the object in,
        # if any
        if "namespace" in yml_object["metadata"]:
            namespace = yml_object["metadata"]["namespace"]
        try:
            # Expect the user to create namespaced objects more often
            if hasattr(k8s_api, "delete_namespaced_{0}".format(kind)):
                resp = getattr(k8s_api, "delete_namespaced_{0}".format(kind))(
                    name=yml_object["metadata"]["name"],
                    body=client.V1DeleteOptions(propagation_policy="Foreground", grace_period_seconds=5),
                    namespace=namespace,
                )
            else:
                resp = getattr(k8s_api, "delete_{0}".format(kind))(
                    name=yml_object["metadata"]["name"],
                    body=client.V1DeleteOptions(propagation_policy="Foreground", grace_period_seconds=5),
                )
            LOG.info("{}/{} delete. status='{}'".format(kind, yml_object["metadata"]["name"], str(resp.status)))
        except ApiException as e:
            if allow_not_find and json.loads(e.body)["code"] == 404:
                LOG.info("{}/{} delete. code='{}'".format(kind, yml_object["metadata"]["name"], str(e)))
            else:
                raise e
    return k8s_api


def create_deployment(
    namespace,
    applicationName,
    image,
    containerPort,
    requestCpu,
    requestMemory,
    limitCpu,
    limitMemory,
    envs,
    nodeAffinity,
    podAffinity,
    command,
    args,
    volumesJson,
    hostPort=None,
    hostPortUse=True,
    containerUserId=None,
    replicasCount=1,
    hostname=None,
    customizeVolumes=None,
    hostAliases=None,
    hostNetwork=False,
    requestGpu=None,
    limitGpu=None,
    gpuType="nvidia.com/gpu",
    workingDir=None,
    securityContext=None,
    strategy=None,
):
    """
    创建deploymemt
    :param namespace: str
    :param applicationName:str 应用的名字
    :param hostPort: number　list
    :param image: str 镜像路径及版本 "xxx:1.0
    :param containerPort: number list
    :param requestCpu: number
    :param requestMemory: number
    :param limitCpu: number
    :param limitMemory: number
    :param nodeAffinity: bool True 代表是节点亲和的
    :param podAffinity: str 亲和节点的名字,None,"",False 代表不亲和的pod
    :param volumesJson: dict json 卷可用挂多个，dict的key为主机文件路径，value为容器文件路径
    :param envs: dict json 容器环境变量 dict的key为env的key,value为env的value,还需将dict转为json
    :param containerUserId: 启动容器使用的默认用户的uid
    :param customizeVolumes: {'volumes':[],'volumeMounts':[]} 自定义挂卷 ，
    :param hostAliases: [dict]
    :return:
    """
    # 当hostNetwork为true时，hostPortUse就不需要了
    if hostNetwork:
        hostPortUse = False
    if hostPortUse and not hostPort:
        hostPort = available_port(len(containerPort))
        if not hostPort:
            raise InternalServerError(gettext("creat project failed"))

    if not gpuType:
        gpuType = "nvidia.com/gpu"

    if not requestGpu:
        requestGpu = 0

    if not limitGpu:
        requestGpu = 0

    # 替换掉模板中的必须参数
    deployment_str = template_str.format(
        applicationName=applicationName,
        namespace=namespace,
        image=image,
        requestCpu=requestCpu,
        requestMemory=requestMemory,
        limitCpu=limitCpu,
        limitMemory=limitMemory,
        apiServerUrl=K8S_URL,
        k8sConfigFile="/config",
        podAffinity=podAffinity,
        replicase_count=replicasCount,
        REGISTRY=config.REGISTRY,
        limitGpu=limitGpu,
        requestGpu=requestGpu,
        gpuType=gpuType,
    )

    deployment = yaml.load(deployment_str)

    if not requestCpu:
        del deployment["spec"]["template"]["spec"]["containers"][0]["resources"]["requests"]["cpu"]

    if not requestMemory:
        del deployment["spec"]["template"]["spec"]["containers"][0]["resources"]["requests"]["memory"]

    if not limitCpu:
        del deployment["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]["cpu"]

    if not limitMemory:
        del deployment["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]["memory"]

    if not requestGpu:
        del deployment["spec"]["template"]["spec"]["containers"][0]["resources"]["requests"][gpuType]

    if not limitGpu:
        del deployment["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"][gpuType]

    # 设置hostname
    if hostname:
        deployment["spec"]["template"]["spec"]["hostname"] = hostname

    # 组装ports
    ports = []

    # 设置hostNetwork
    if hostNetwork:
        deployment["spec"]["template"]["spec"]["hostNetwork"] = hostNetwork
        for i in range(len(hostPort)):
            ports.append({"containerPort": int(hostPort[i])})
    else:
        for i in range(len(containerPort)):
            if hostPortUse:
                ports.append({"containerPort": int(containerPort[i]), "hostPort": int(hostPort[i])})
            else:
                ports.append({"containerPort": int(containerPort[i])})
    deployment["spec"]["template"]["spec"]["containers"][0]["ports"] = ports

    # 设置工作目录
    if workingDir:
        deployment["spec"]["template"]["spec"]["containers"][0]["workingDir"] = workingDir

    # 设置hostAliases
    if hostAliases:
        deployment["spec"]["template"]["spec"]["hostAliases"] = hostAliases

    if command:
        deployment["spec"]["template"]["spec"]["containers"][0]["command"] = command

    if args:
        deployment["spec"]["template"]["spec"]["containers"][0]["args"] = args

    # pod亲和
    if not podAffinity:
        del deployment["spec"]["template"]["spec"]["affinity"]
    # 环境变量
    if envs:
        if type(envs) == str:
            envs = json.loads(envs)
        env = []
        for key in envs:
            env.append({"name": key, "value": envs[key]})
        deployment["spec"]["template"]["spec"]["containers"][0]["env"] = env

    if volumesJson or customizeVolumes:
        if type(volumesJson) == str:
            volumesJson = json.loads(volumesJson)
        volumesDict = volumesJson

        if type(customizeVolumes) == str:
            customizeVolumes = json.loads(customizeVolumes)

        # 需要挂卷
        volumeMounts = []
        volumes = []
        initVolumeMounts = []

        index = 0
        if volumesDict:
            for key in volumesDict:
                volumeMount = {
                    "name": applicationName + "-volume-" + str(index),
                    "mountPath": volumesDict[key],
                }  # 容器内路径
                volumeMounts.append(volumeMount)
                volume = {"name": applicationName + "-volume-" + str(index), "hostPath": {"path": key}}  # 本地路径
                volumes.append(volume)
                initVolumeMounts.append(volumeMount)
                index += 1
        if customizeVolumes:
            for i in range(len(customizeVolumes["volumes"])):
                volumes.append(customizeVolumes["volumes"][i])
            for i in range(len(customizeVolumes["volumeMounts"])):
                volumeMounts.append(customizeVolumes["volumeMounts"][i])
        deployment["spec"]["template"]["spec"]["containers"][0]["volumeMounts"] = volumeMounts
        deployment["spec"]["template"]["spec"]["volumes"] = volumes

        # 如果是jupyter的镜像，那么就需要改变挂载文件的所有者
        if image.__contains__("jupyter") or image.__contains__("notebook"):
            deployment["spec"]["template"]["spec"]["initContainers"][1]["volumeMounts"] = initVolumeMounts

    if not nodeAffinity:
        del deployment["spec"]["template"]["spec"]["serviceAccountName"]
        if image.__contains__("jupyter") or image.__contains__("notebook"):
            del deployment["spec"]["template"]["spec"]["initContainers"][0]
        else:
            del deployment["spec"]["template"]["spec"]["initContainers"]
    if containerUserId != None:
        deployment["spec"]["template"]["spec"]["containers"][0]["securityContext"]["runAsUser"] = containerUserId
    if securityContext:
        deployment["spec"]["template"]["spec"]["containers"][0]["securityContext"] = securityContext
    if strategy:
        deployment["spec"]["strategy"] = strategy
    LOG.info("create deployment: %s", deployment)
    result = create_deployment_by_body(namespace=namespace, body=deployment)

    if hostPortUse and result["result"]:
        use_port(hostPort, applicationName)
    return result


def use_port(ports, name):
    """
    将使用的port存入mysql
    :param port:
    :return:
    """
    with sqlalchemy_session() as session:
        for port in ports:
            port = Port(id=int(port), name=name)
            session.add(port)
        try:
            session.flush()
        except Exception as e:
            LOG.exception(e)
            raise InternalServerError(gettext("port used"))


def delete_deployment(namespace, deployment_name):
    try:
        body = V1DeleteOptions()
        body.propagation_policy = "Foreground"  # 删除deployment的时候，把副本集一起删除了
        resp = k8s_client().v1api.delete_namespaced_deployment(name=deployment_name, namespace=namespace, body=body)
        LOG.info("delete deployment: %s", resp)
        release_port(deployment_name)
        return {"result": True, "msg": resp}
    except Exception as e:
        LOG.exception("delete deployment error: %s", e)
        raise NotFoundException(
            gettext(
                "{namespace}/{deployment_name} not found".format(namespace=namespace, deployment_name=deployment_name)
            )
        )


def get_namespaces():
    names = []
    try:
        resp = k8s_client().v1.list_namespace()
        for i in resp.items:
            names.append(i.metadata.name)
        return {"result": True, "msg": names}
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(gettext("get namespaces error"))


def create_namespace(name, body=None):
    meta = V1ObjectMeta(name=name)
    target = V1ObjectReference()
    if not body:
        body = V1Binding(metadata=meta, target=target)
    try:
        resp = k8s_client().v1.create_namespace(body)
        LOG.info("create namespace: %s", name)
    except Exception as e:
        LOG.exception("create namespace error: %s", e)
        return
    # 对该命名空间创建serviceAccount，以及clusterRole
    service_account_name = "dap"
    create_service_account(namespace=name, name=service_account_name)
    LOG.info("create serviceAccount: %s", service_account_name)
    create_cluster_role_binding(
        name=name + "-" + service_account_name,
        role_name="cluster-admin",
        namespace=name,
        service_account_name=service_account_name,
    )
    LOG.info("create clusterRoleBinding: %s", name + "-" + service_account_name)
    # except Exception as e:
    #     LOG.exception("create namespace error: %s", e)
    #     raise ConflictException(gettext("{name} conflict".format(name=name)))
    return {"result": True}


def delete_namespace(name, body=None):
    if not body:
        body = V1DeleteOptions()
    try:
        resp = k8s_client().v1.delete_namespace(name=name, body=body)
        LOG.info("delete namespace: %s", name)
    except Exception as e:
        LOG.exception("delete namespace error: %s", e)
        # raise NotFoundException(gettext("{name} not found".format(name=name)))

    # 删除对应的serviceAccount以及clusterRoleBinding
    service_account_name = "dap"
    delete_cluster_role_binding(name + "-" + service_account_name)
    LOG.info("delete clusterRoleBinding: %s", name + "-" + service_account_name)
    delete_service_account(namespace=name, name=service_account_name)
    LOG.info("delete serviceAccount: %s", service_account_name)

    return {"result": True}


def nodes_available():
    ready_nodes = []
    try:
        for n in k8s_client().v1.list_node().items:
            for status in n.status.conditions:
                if status.status == "True" and status.type == "Ready":
                    ready_nodes.append(n.metadata.name)
    except Exception as e:
        LOG.exception("nodes available error: %s", e)
        raise InternalServerError(gettext("nodes available error"))
    return {"result": True, "msg": ready_nodes}


def create_deployment_by_body(namespace, body):
    try:
        # 先判断namespace 是否存在,不存在就创建一个
        namespaces = get_namespaces()
        if namespaces["result"]:
            if namespace not in namespaces["msg"]:
                result = create_namespace(namespace)
                if not result["result"]:
                    return result

        resp = k8s_client().v1api.create_namespaced_deployment(namespace=namespace, body=body)
        LOG.info("create deployment by body response: %s", resp)
    except Exception as e:
        if e.status == 422 or e.status == 400:
            raise BadRequestException(
                gettext(
                    "{namespace}/{deployment_name}  bad request".format(
                        namespace=namespace, deployment_name=body["metadata"]["name"]
                    )
                )
            )
        LOG.exception("create deployment by body error: %s", e)
        raise ConflictException(
            gettext("{namespace}/{name} exist".format(namespace=namespace, name=body["metadata"]["name"]))
        )
    return {"result": True, "msg": resp}


def create_service_by_body(namespace, body):
    try:
        # 先判断namespace 是否存在,不存在就创建一个
        namespaces = get_namespaces()
        if namespaces["result"]:
            if namespace not in namespaces["msg"]:
                result = create_namespace(namespace)
                if not result["result"]:
                    return result

        resp = k8s_client().v1.create_namespaced_service(namespace=namespace, body=body)
        LOG.info("create deployment by body response: %s", resp)
    except Exception as e:
        if e.status == 422 or e.status == 400:
            raise BadRequestException(
                gettext(
                    "{namespace}/{service_name}  bad request".format(
                        namespace=namespace, service_name=body["metadata"]["name"]
                    )
                )
            )
        LOG.exception("create service_name by body error: %s", e)
        raise ConflictException(
            gettext("{namespace}/{name} exist".format(namespace=namespace, name=body["metadata"]["name"]))
        )
    return {"result": True, "msg": resp}


def get_deployment(namespace, deployment_name):
    try:
        deployment = k8s_client().v1api.read_namespaced_deployment(namespace=namespace, name=deployment_name)
        return {"result": True, "msg": deployment}
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(
            gettext("{namespace}/{deployment} not found".format(namespace=namespace, deployment=deployment_name))
        )


def update_deployment(namespace, deployment_name, body):
    try:
        return k8s_client().v1api.patch_namespaced_deployment(name=deployment_name, namespace=namespace, body=body)
    except Exception as e:
        LOG.exception("update_deployment error: %s}", e)
        raise NotFoundException(
            gettext("{namespace}/{name} not found".format(namespace=namespace, name=deployment_name))
        )


def set_deployment_replicas(namespace, deployment_name, replicas):
    """
    修改deployment的replicas数量
    :param namespace: str
    :param deployment_name: str
    :param replicas: int
    :return:
    """
    result = get_deployment(namespace, deployment_name)
    if result["result"]:
        result["msg"].spec.replicas = replicas
    return update_deployment(namespace, deployment_name, result["msg"])


def get_deployment_result(namespace, deployment_name):
    """
    获取deployment创建的结果
    :param namespace:　str
    :param deployment_name: str
    :return: dict  dict['result']为False时，有失败类型dict['type'] ERROR表示python程序错误，有异常,CREATE_FAIL表示deployment创建失败，
                                                                CREATING 表示正在创建中
    """
    try:
        # 得到deployment详细信息
        result = get_deployment(namespace=namespace, deployment_name=deployment_name)

        if result["result"]:
            deployment = result["msg"]
        else:
            result["type"] = "ERROR"
            return result
        # 得到pod的详细信息
        result = get_pod_by_deployment_name(namespace, deployment_name)
        if result["result"]:
            pod = result["msg"]
        else:
            result["type"] = "ERROR"
            return result
        # 根据pod和deployment配合确定应用状态
        pod_status = pod.status
        deployment_status = deployment.status
        replicas_count = deployment_status.ready_replicas
        # 正常以及启动的情况
        if pod_status.phase == "Running" and replicas_count:
            result["result"] = True
            host_ip = pod_status.host_ip
            ports = []
            for i in range(len(pod.spec.containers[0].ports)):
                ports.append(pod.spec.containers[0].ports[i].host_port)
            result["msg"] = {"ip": host_ip, "port": ports}
            return result
        # 正在启动中
        elif pod_status.phase == "Pending":
            result = {"result": False, "type": "CREATING"}
        # 启动失败
        else:
            result = {"result": False, "type": "CREATE_FAIL"}
        waiting_reason = pod.status.container_statuses[0].state.waiting.reason
        result["msg"] = waiting_reason
        return result

    except AttributeError as e:
        return {"result": False, "type": "CREATING", "msg": "nodeAffinity is running"}
    except TypeError as e:
        return {"result": False, "type": "CREATING", "msg": "nodeAffinity is running"}
    except Exception as e:
        LOG.exception("get deployment result error: %s", e)
        raise NotFoundException(
            gettext(
                "{namespace}/{deployment_name} not found".format(namespace=namespace, deployment_name=deployment_name)
            )
        )


def get_pod_status_by_deployment(namespace, deployment_name):
    result = get_pod_by_deployment_name(namespace=namespace, deployment_name=deployment_name)
    if result["result"]:
        return result["msg"].status
    else:
        return result


def get_pod_by_deployment_name(namespace, deployment_name, multiple=False):
    try:
        pods = []
        list = k8s_client().v1.list_namespaced_pod(namespace=namespace)
        for pod in list.items:
            dic = dict(pod.to_dict())
            if "app" in dic["metadata"]["labels"].keys() and dic["metadata"]["labels"]["app"] == deployment_name:
                if multiple:
                    pods.append(pod)
                else:
                    return {"result": True, "msg": pod}
        if multiple:
            return pods
        return {"result": False, "msg": "no pod has label 'app:" + deployment_name + "'"}
    except Exception as e:
        LOG.exception("get pod by deployment name error: %s", e)
        raise NotFoundException(
            "{namespace}/{deployment_name} not found".format(namespace=namespace, deployment_name=deployment_name)
        )


def available_port(count=1):
    """
    得到可用的端口
    :return:
    """
    with sqlalchemy_session() as session:
        use_list = session.query(Port.id).all()
    # 先获得所有已使用的端口信息
    # use_list = list(etcd_ls(key=ETCD_PORT_PATH, load_json=False).keys())
    unuse_list = []
    # 所有端口
    port_ranges = str(K8S_PORT_RANGE).split(",")
    for port_range in port_ranges:
        for port in range(int(port_range.split("-")[0]), int(port_range.split("-")[1]) + 1):
            if port not in use_list:
                unuse_list.append(str(port))
    # 随机获取端口
    list_len = len(unuse_list)
    if not list_len:
        return 0
    ports = []
    indexs = []
    while len(indexs) < count:
        index = int(random.uniform(0, list_len))
        if index not in indexs:
            indexs.append(indexs)
            ports.append(int(unuse_list[index]))
    return ports


def release_port(deployment_name):
    with sqlalchemy_session() as session:
        session.query(Port).filter(Port.name == deployment_name).delete()


def get_deployment_pod_events(namespace, deployment_name):
    """
    查询deployment及其pod的events
    :param namespace:
    :param deployment_name:
    :return:
    """
    try:
        # 先查询该namespace下所有的events
        namespace_events = k8s_client().v1.list_namespaced_event(namespace)
        # 根据deployment获得pod名
        result = get_pod_by_deployment_name(namespace=namespace, deployment_name=deployment_name)
        pod = result["msg"]
        pod_name = pod.metadata.name
        pod_events = []
        deployment_events = []
        # 根据deployment和pod名过滤
        for i in namespace_events.items:
            if i.involved_object.name == pod_name:
                pod_events.append(i)
            if i.involved_object.name == deployment_name:
                deployment_events.append(i)
        result = deployment_events + pod_events
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(
            gettext(
                "{namespace}/{deployment_name} not found".format(namespace=namespace, deployment_name=deployment_name)
            )
        )
    return result


def get_deployment_pods_containers(namespace, deployment_name):
    """
    得到该deployment的所有container
    :param namespace:
    :param deployment:
    :return:
    """
    try:
        container_list = []
        # 得到所有的pods
        pods = get_pod_by_deployment_name(namespace=namespace, deployment_name=deployment_name, multiple=True)
        # 得到所有的container_name
        for pod in pods:
            container_names = []
            for container in pod.spec.containers:
                container_names.append(container.name)
            container_list.append({"pod_name": pod.metadata.name, "containers": container_names})
        return container_list
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(
            gettext(
                "{namespace}/{deployment_name} not found".format(namespace=namespace, deployment_name=deployment_name)
            )
        )


def get_pod_log(namespace, pod_name, container_name=None, log_count=1000):
    """
    返回容器内的日志,默认最后1000行
    :param namespace:
    :param deployment_name:
    :param pod_name:
    :param container_namelog_count:
    :return:
    """
    try:
        log = k8s_client().v1.read_namespaced_pod_log(
            name=pod_name, namespace=namespace, tail_lines=log_count, container=container_name
        )
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(
            gettext(
                "{namespace}/{pod_name}/{container_name} not found".format(
                    namespace=namespace, pod_name=pod_name, container_name=container_name
                )
            )
        )
    return log


def create_service(namespace, service_name, container_ports, cluster_ip=None, type="ClusterIP"):
    """
    :param namespace:
    :param service_name:
    :param container_port: list
    :param cluster_ip: str 为None也需要传str  "None"
    :return:
    """

    service = V1Service()
    metadata = V1ObjectMeta()
    metadata.labels = {"app": service_name}
    metadata.name = service_name
    service.metadata = metadata
    spec = V1ServiceSpec()
    spec.type = type
    spec.selector = {"app": service_name}
    ports = []
    for port in container_ports:
        p = V1ServicePort(port=port, target_port=port, name=service_name + str(port))
        ports.append(p)
    spec.ports = ports
    if cluster_ip:
        spec.cluster_ip = cluster_ip
    service.spec = spec
    try:
        return k8s_client().v1.create_namespaced_service(namespace, service)
    except Exception as e:
        LOG.exception(e)
        ConflictException(gettext("{namespace}/{name} exist".format(namespace=namespace, name=service_name)))


def get_service(namespace, service_name):
    try:
        return k8s_client().v1.read_namespaced_service(service_name, namespace)
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(gettext("{namespace}/{name} not found".format(namespace=namespace, name=service_name)))


def delete_service(namespace, service_name):
    """
    :param namespace:
    :param name:
    :return:
    """
    try:
        body = V1DeleteOptions()
        return k8s_client().v1.delete_namespaced_service(name=service_name, namespace=namespace, body=body)
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(gettext("{namespace}/{name} not found".format(namespace=namespace, name=service_name)))


def create_service_account(namespace, name):
    metadata = V1ObjectMeta(name=name, namespace=namespace)
    body = V1ServiceAccount(metadata=metadata)
    try:
        return k8s_client().v1.create_namespaced_service_account(namespace=namespace, body=body)
    except Exception as e:
        LOG.exception(e)


def delete_service_account(namespace, name):
    body = V1DeleteOptions()
    try:
        return k8s_client().v1.delete_namespaced_service_account(name=name, namespace=namespace, body=body)
    except Exception as e:
        LOG.exception(e)


def create_cluster_role_binding(name, role_name, namespace, service_account_name):
    """
    将serviceAccount和ClusterRole绑定,支持同时绑定多个serviceAccount,
    多个绑定时，需要namespace和service_account_name的下标要对应
    :param name:
    :param role_name:
    :param namespace: serviceAccount的命名空间
    :param service_account_name:
    :return:
    """

    metadata = V1ObjectMeta(name=name)

    role_ref = V1RoleRef(api_group="rbac.authorization.k8s.io", kind="ClusterRole", name=role_name)

    subjects = []
    if type(namespace) == list and type(service_account_name) == list:
        for i in range(len(namespace)):
            subject = V1Subject(kind="ServiceAccount", name=service_account_name, namespace=namespace)
            subjects.append(subject)
    else:
        subject = V1Subject(kind="ServiceAccount", name=service_account_name, namespace=namespace)
        subjects.append(subject)
    try:
        body = V1ClusterRoleBinding(metadata=metadata, role_ref=role_ref, subjects=subjects)
        return k8s_client().rbacAuthorizationV1Api.create_cluster_role_binding(body)
    except ApiException as e:
        if e.status == 409:
            LOG.exception(e)
        else:
            raise ConflictException("ClusteRoleBinding {} exist".format(name))


def delete_cluster_role_binding(name):
    body = V1DeleteOptions()
    try:
        return k8s_client().rbacAuthorizationV1Api.delete_cluster_role_binding(name=name, body=body)
    except Exception as e:
        LOG.exception(e)


def create_config_map(namespace, file_path):
    """
    通过yaml文件创建configMap,支持一个yaml中写多个configMap用'---'隔开
    :param namespace:
    :param file_path: yaml文件所在路径
    :return:
    """
    bodys = yaml_to_dict(file_path)
    config_maps = []
    for body in bodys:
        config_map = k8s_client().v1.create_namespaced_config_map(namespace=namespace, body=body)
        config_maps.append(config_map)
    return config_maps


def check_dap_rbac(namespace):
    """
    检查dadp项目的rbac权限
    :return:
    """
    try:
        k8s_client().v1.read_namespaced_service_account(name="dap", namespace=namespace)
    except Exception as e:
        LOG.exception("{namespace} serviceAccount dap not found".format(namespace=namespace))
        if e.status == 404:
            create_service_account(namespace=namespace, name="dap")
    try:
        k8s_client().rbacAuthorizationV1Api.read_cluster_role_binding(name=namespace + "-dap")
    except Exception as e:
        LOG.exception("cluster_role {namespace}-dap exist".format(namespace=namespace))
        if e.status == 404:
            create_cluster_role_binding(
                name=namespace + "-dap", role_name="cluster-admin", namespace=namespace, service_account_name="dap"
            )


def check_dap_config_map(namespace):
    """
    更新configmap
    :param namespace:
    :return:
    """
    bodys = yaml_to_dict(file_path=config.CONFIG_MAP_PATH)
    for body in bodys:
        try:
            k8s_client().v1.patch_namespaced_config_map(name=body["metadata"]["name"], namespace=namespace, body=body)
        except Exception as e:
            if e.status == 404:
                k8s_client().v1.create_namespaced_config_map(namespace=namespace, body=body)


def get_master_node_ip():
    """
    :return: [int]
    """
    master_ips = []
    master_nodes = k8s_client().v1.list_node(label_selector="node-role.kubernetes.io/master=").items
    for node in master_nodes:
        for address in node.status.addresses:
            if address.type == "InternalIP":
                master_ips.append(address.address)
                break
    return master_ips


# ----------------------------------------------------#
def yaml_to_dict(file_path):
    # 读取yaml文件转为[{},{}]
    with open(file_path) as f:
        file_str = f.read()
    return yaml_str_to_dict(file_str)


def yaml_str_to_dict(yaml_str):
    config_strs = yaml_str.split("---")
    bodys = []
    for i in config_strs:
        bodys.append(yaml.load(i))
    return bodys


def apply_deployment(namespace, body):
    # 由于我们创建比更新多很多,所以先调创建,如果存在,就更新
    try:
        k8s_client().v1api.create_namespaced_deployment(namespace=namespace, body=body)
        LOG.info("{} deployment created".format(body["metadata"]["name"]))
    except Exception as e:
        if e.status == 409:
            deployment = k8s_client().v1api.patch_namespaced_deployment(
                name=body["metadata"]["name"], namespace=namespace, body=body
            )
            LOG.info("{} deployment updated".format(deployment.metadata.name))
        else:
            LOG.exception(e)
            raise BadRequestException(gettext("create deployment error"))


def apply_service(namespace, body):
    try:
        k8s_client().v1.create_namespaced_service(namespace=namespace, body=body)
        LOG.info("{} service created".format(body["metadata"]["name"]))
    except Exception as e:
        if e.status == 409:
            service = k8s_client().v1.patch_namespaced_service(
                name=body["metadata"]["name"], namespace=namespace, body=body
            )
            LOG.info("{} service updated".format(service.metadata.name))
        else:
            LOG.exception(e)
            raise BadRequestException(gettext("create service error"))


def apply_yaml_str(yaml_str, namespace="default"):
    """
    根据yaml的字符串
    :param yaml_str:
    :param namespace:
    :return:
    """
    apply_bodys(yaml_str_to_dict(yaml_str), namespace)


def apply_parameter(yaml_path, parameters: dict, namespace="default"):
    """
    通过yaml创建，但是可以指定替换数据，用dict传入
    :param yaml_path:
    :param parameters:
    :param namespace:
    :return:
    """
    with open(yaml_path) as f:
        file_str = f.read()
    yaml_str = pystache.render(file_str, parameters)
    apply_bodys(yaml_str_to_dict(yaml_str), namespace)


def apply_yaml(yaml_path, namespace):
    apply_bodys(yaml_to_dict(yaml_path), namespace)


def check_yaml_namespace(body, namespace):
    if "metadata" not in body:
        raise KeyError("metadata")
    if "namespace" in body["metadata"]:
        resource_namespace = body["metadata"]["namespace"]
    if resource_namespace and namespace != "default" and resource_namespace != namespace:
        raise BadRequestException(
            gettext(
                "namespace not match for yaml and parameter, yaml is {}, parameter is {}".format(
                    resource_namespace, namespace
                )
            )
        )
    return resource_namespace


def get_namespace(name):
    try:
        namespace = k8s_client().v1.read_namespace(name)
        return namespace
    except Exception as e:
        LOG.exception(e)
        if e.status == 404:
            return False
        else:
            raise e


def bodys_operation(bodys, namespace, operation):
    for body in bodys:
        namespace = check_yaml_namespace(body, namespace)
        # 检查namespace是否存在
        if not get_namespace(namespace):
            create_namespace(namespace)
        if operation == "apply":
            if body["kind"] == "Deployment":
                apply_deployment(namespace, body)
            elif body["kind"] == "Service":
                apply_service(namespace, body)
            elif body["kind"] == "Job":
                apply_job(namespace, body)
            else:
                LOG.exception("unknow resource type {}".format(body["kind"]))
        elif operation == "delete":
            resource_name = body["metadata"]["name"]
            if body["kind"] == "Deployment":
                delete_deployment(namespace, resource_name)
            elif body["kind"] == "Service":
                delete_service(namespace, resource_name)
            elif body["kind"] == "Job":
                delete_job(namespace, resource_name)
            else:
                LOG.exception("unknow resource type {}".format(body["kind"]))


def apply_job(namespace, body):
    try:
        job = k8s_client().batchV1Api.create_namespaced_job(namespace=namespace, body=body)
        LOG.info("{} job created".format(body["metadata"]["name"]))
        return job
    except Exception as e:
        if e.status == 409:
            job = k8s_client().batchV1Api.patch_namespaced_job(
                name=body["metadata"]["name"], namespace=namespace, body=body
            )
            LOG.info("{} job updated".format(job.metadata.name))
        else:
            LOG.exception(e)
            raise BadRequestException(gettext("create job error"))


def delete_job(namespace, job_name):
    """
    :param namespace:
    :param name:
    :return:
    """
    try:
        body = V1DeleteOptions()
        return k8s_client().batchV1Api.delete_namespaced_job(name=job_name, namespace=namespace, body=body)
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(gettext("{namespace}/{name} job not found".format(namespace=namespace, name=job_name)))


def apply_bodys(bodys, namespace="default"):
    """
    类似kubectl apply -f <yaml_path> -n <namespace>
    :param yaml_path: yaml 文件路径
    :param namespace: 命名空间
    :return:
    """
    bodys_operation(bodys=bodys, namespace=namespace, operation="apply")


def delete_parameter(yaml_path, parameters: dict, namespace="default"):
    with open(yaml_path) as f:
        file_str = f.read()
    yaml_str = pystache.render(file_str, parameters)
    delete_body(yaml_str_to_dict(yaml_str), namespace=namespace)


def delete_body(bodys, namespace="default"):
    """
    删除资源，类似delete -f <yaml_path> -n <namespace>
    :param bodys:
    :param namespace:
    :return:
    """
    bodys_operation(bodys=bodys, namespace=namespace, operation="delete")


def create_priority_class(name, value, global_default=False, description=""):
    metadata = V1ObjectMeta(name=name)
    body = V1beta1PriorityClass(metadata=metadata, value=value, global_default=global_default, description=description)
    try:
        if config.K8S_VERSION > "1.10":
            return k8s_client().SchedulingV1Api.create_priority_class(body)
        else:
            return k8s_client().SchedulingV1alpha1Api.create_priority_class(body)
    except Exception as e:
        LOG.exception(e)
        raise ConflictException(gettext("priority_class {name} exist".format(name=name)))


def list_priority_class():
    if config.K8S_VERSION > "1.10":
        return k8s_client().SchedulingV1Api.list_priority_class()
    else:
        return k8s_client().SchedulingV1alpha1Api.list_priority_class()


def create_resource_quota(namespace, name, cpu, memory, gpu):
    namespace = namespace
    metadata = V1ObjectMeta(name=name)
    hard = {
        "limits.cpu": cpu,
        "limits.memory": str(memory) + 'Gi',
        "requests.cpu": cpu,
        "requests.memory": str(memory) + 'Gi',
        "requests.nvidia.com/gpu": gpu,
    }
    spec = V1ResourceQuotaSpec(hard=hard)
    body = V1ResourceQuota(metadata=metadata, spec=spec)
    try:
        return k8s_client().v1.create_namespaced_resource_quota(namespace, body)
    except Exception as e:
        LOG.error(e)
        # raise ConflictException(gettext("ResourceQuota {} exist".format(name)))


def get_resource_quota(name, namespace):
    try:
        resource_quota = k8s_client().v1.read_namespaced_resource_quota(name=name, namespace=namespace)
        return resource_quota
    except Exception as e:
        LOG.exception(e)
        raise NotFoundException(gettext("resource quota {}/{} not found".format(namespace, name)))


def update_resource_quota(name, namespace, cpu, memory, gpu):
    body = get_resource_quota(name, namespace)
    body.spec.hard["limits.cpu"] = cpu
    body.spec.hard["requests.cpu"] = cpu
    body.spec.hard["limits.memory"] = str(memory) + "Gi"
    body.spec.hard["requests.memory"] = str(memory) + "Gi"
    body.spec.hard["requests.nvidia.com/gpu"] = gpu

    k8s_client().v1.patch_namespaced_resource_quota(name=name, namespace=namespace, body=body)


def delete_limit_range(name, space_name):
    k8s_client().v1.delete_namespaced_limit_range(name=name, namespace=space_name)


def delete_resource_quota(name, space_name):
    k8s_client().v1.delete_namespaced_resource_quota(name=name, namespace=space_name)
