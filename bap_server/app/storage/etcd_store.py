# -*- coding: utf-8 -*-

"""
@author: yankay
"""
import json
import logging
import ssl
import time
from collections import OrderedDict
from urllib.parse import urlparse
from urllib import parse

import etcd
from etcd import EtcdKeyNotFound
from app.config.common import config

CLIENT_CERT_AUTH_CONFIG = config.CLIENT_CERT_AUTH_CONFIG
ETCD_URL = config.ETCD_URL
from app.storage.etcd_lock import EtcdLock

LOG = logging.getLogger(__name__)

ETCD_CLIENTS = {}

"""
DOCKER PATH
"""
DOCKER_BASE_DIR = "/docker"
SWARM_BASE_DIR = "/".join((DOCKER_BASE_DIR, "swarm")) + "/"

SWARM_PRIMARY_PATH = SWARM_BASE_DIR + "leader"


class ETCDClient(etcd.Client):
    def __init__(self, ssl_verify=True, *args, **kwargs):
        super(ETCDClient, self).__init__(*args, **kwargs)
        if not ssl_verify and self._protocol != "http":
            # according to pyinstaller bug, we have to specify ssl_version manually
            ssl_version = getattr(ssl, "PROTOCOL_TLS", None) or getattr(ssl, "PROTOCOL_SSLv23")
            self.http.connection_pool_kw["ssl_version"] = ssl_version
            self.http.connection_pool_kw["cert_reqs"] = ssl.CERT_REQUIRED
            self.http.connection_pool_kw["assert_hostname"] = False


def etcd_client(etcd_url=ETCD_URL):
    global ETCD_CLIENTS

    if etcd_url not in ETCD_CLIENTS:
        url_parts = urlparse(ETCD_URL)
        if config.CLIENT_CERT_AUTH:
            cert, ca_cert = CLIENT_CERT_AUTH_CONFIG
            client = ETCDClient(
                ssl_verify=False,
                host=url_parts.hostname,
                port=url_parts.port,
                protocol="https",
                cert=cert,
                ca_cert=ca_cert,
            )
        else:
            client = ETCDClient(
                ssl_verify=False,
                host=url_parts.hostname,
                port=url_parts.port,
                protocol="http",
            )
        ETCD_CLIENTS[etcd_url] = client

    return ETCD_CLIENTS[etcd_url]


def get_etcd_lock(lock_key, token=None):
    """
    :param lock_key:
    :param value: This param must be unique between other instances.
    :return:
    """
    return EtcdLock(etcd_client(), lock_key=lock_key, token=token)


def etcd_ls(key, recursive=False, load_json=True):
    try:
        leaf = etcd_client().read(parse.quote(key), recursive=recursive)
        res = OrderedDict()
        if len(leaf._children) == 0:
            return res
        for r in leaf.leaves:
            l = len(key)
            if not key.endswith("/"):
                l += 1
            k = r.key[l:]
            res[k] = r.value
            if r.value is not None and len(r.value) > 0 and load_json:
                res[k] = json.loads(r.value)
        return res
    except EtcdKeyNotFound:
        return {}


def etcd_mkdir(key):
    try:
        return etcd_client().get(parse.quote(key))
    except EtcdKeyNotFound:
        return etcd_client().write(parse.quote(key), value=None, dir=True, prevExist=False)


def etcd_get(key, load_json=True, quiet=True):
    try:
        r = etcd_client().get(parse.quote(key))
        res = r.value
        if r.value is not None and len(r.value) > 0 and load_json:
            res = json.loads(r.value)
        return res
    except EtcdKeyNotFound:
        if quiet:
            return None
        raise
    except Exception as e:
        # 当 key 中有空格或者是中文的时候,会报400错，而且报错信息不包含key，因此打印一下，方便排查.
        LOG.error("etcd_get %s error: %s" % (key, e))
        raise


def etcd_set(key, value):
    """向etcd添加key

    Args:
        key ([type]): [description]
        value ([type]): [description]
    """
    return etcd_client().set(parse.quote(key), value)


def etcd_delete(key):
    """删除指定key

    Args:
        key ([type]): [description]

    Returns:
        [type]: [description]
    """
    try:
        etcd_client().delete(parse.quote(key))
    except Exception as e:
        LOG.exception(e)


def etcd_watch(key, timeout=0, recursive=None):
    while True:
        try:
            r = etcd_client().watch(parse.quote(key), timeout=timeout, recursive=recursive)
        except etcd.EtcdWatchTimedOut:
            LOG.info("etcd_watch timeout, rewatch now...")
        except Exception as e:
            LOG.error("etcd_watch error: %s" % e)
            time.sleep(1)
        else:
            return r


def etcd_exists(key):
    try:
        etcd_client().get(parse.quote(key))
        return True
    except EtcdKeyNotFound:
        return False


def etcd_version():
    ec = etcd_client()
    data = ec.api_execute("/version", ec._MGET).data.decode("utf-8")
    try:
        return json.loads(data)
    except (TypeError, ValueError):
        raise etcd.EtcdException("Cannot parse json data in the response")


def etcd_wait_ready():
    start = time.time()
    ec = etcd_client()
    while True:
        if time.time() - start > 30:
            return
        try:
            r = ec.api_execute("/version", ec._MGET)
            if r.status == 200:
                return
        except Exception:
            LOG.warning("Fetch etcd version failed, maybe etcd not ready, sleep 1 second to next check.")
        time.sleep(1)


class EtcdStore:
    base_etcd_path = "/dadp/v1"
    schema_class = None
    load_opt = {}
    dump_opt = {}
    model_class = None

    @classmethod
    def _asdict(cls, model=None):
        return cls.schema_class(**cls.dump_opt).dump(model).data

    @classmethod
    def _get_etcd_path(cls, path=None):
        model_name = cls.model_class.__name__.lower()
        if model_name.endswith("model"):
            model_name = model_name[: -len("model")]
        if path:
            return "{}/{}/{}".format(cls.base_etcd_path, model_name, path)
        return cls.base_etcd_path + model_name

    @classmethod
    def load_from_etcd(cls, name):
        data = etcd_get(cls._get_etcd_path(name))
        data, _ = cls.schema_class(**cls.load_opt).load(data)
        if not data:
            return None
        if cls.model_class:
            return cls.model_class(**data)
        else:
            new_class = cls(**data)
        return new_class

    def load_all_from_etcd(cls, name=""):
        result = []
        try:
            tmp = etcd_client().get(parse.quote(cls._get_etcd_path(name + "/"))).children
        except EtcdKeyNotFound:
            return result
        for data_object in tmp:
            if not data_object.value:
                return None
            data, _ = cls.schema_class(**cls.load_opt).loads(data_object.value)
            if cls.model_class:
                result.append(cls.model_class(**data))
            else:
                result.append(cls(**data))
        return result

    @classmethod
    def delete_from_etcd(cls, name):
        etcd_client().delete(parse.quote(cls._get_etcd_path(name)))

    @classmethod
    def save_to_etcd(cls, name, model=None):
        data = cls._asdict(model)
        try:
            etcd_client().set(parse.quote(cls._get_etcd_path(name)), json.dumps(data))
        except EtcdKeyNotFound:
            etcd_client().write(parse.quote(cls._get_etcd_path(name)), json.dumps(data), prevExist=False)


def etcd_session(model, schema, schema_load_opt=None, schema_dump_opt=None):
    """
    usage:
    with EtcdStore(Model,Schema) as etcd_store  :
        model=etcd_store.get('name')
        etcd_store.save(model)
    :param Model:
    :param Schema:
    :param load_opt:
    :param dump_opt:
    :return:
    """
    if not schema_dump_opt:
        schema_dump_opt = {}
    if not schema_load_opt:
        schema_load_opt = {}

    class EtcdStoreSession(EtcdStore):
        base_etcd_path = "/dap"
        schema_class = schema
        load_opt = schema_load_opt
        dump_opt = schema_dump_opt
        model_class = model

        def __init__(self):
            self.etcd_client = etcd_client
            # TODO add opentrace
            pass

        def __enter__(self):
            return self

        def __exit__(self, type, value, trace):
            # TODO close opentrace
            pass

    return EtcdStoreSession()


if __name__ == "__main__":
    # from etcd_store_v3 import etcd_set
    # from etcd_store_v3 import etcd_ls as etcd_ls_v3

    # old_value = etcd_ls("/dap/proxy/router", load_json=False)
    # for k in old_value:
    #     etcd_set("/dap/proxy/router/" + k, old_value[k])

    # print(etcd_ls_v3("/dap/proxy/router", load_json=False))
    # etcd_delete("dadsad")
    etcd_set("dadsad", "dasda")
    # print(etcd_watch("dadsad"))
