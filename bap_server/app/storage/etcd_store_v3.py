# -*- coding: utf-8 -*-

"""
@author: goofy
"""
import json
import logging
import ssl
import time
from collections import OrderedDict
from urllib.parse import urlparse
from urllib import parse

import etcd3
from etcd import EtcdKeyNotFound

# from app.config.common import config

# CLIENT_CERT_AUTH_CONFIG = config.CLIENT_CERT_AUTH_CONFIG
# ETCD_URL = config.ETCD_URL
ETCD_URL = "etcd://10.23.20.41:31312"
from app.storage.etcd_lock import EtcdLock

LOG = logging.getLogger(__name__)

ETCD_CLIENTS = {}

"""
DOCKER PATH
"""
DOCKER_BASE_DIR = "/docker"
SWARM_BASE_DIR = "/".join((DOCKER_BASE_DIR, "swarm")) + "/"

SWARM_PRIMARY_PATH = SWARM_BASE_DIR + "leader"


class ETCDClient(etcd3.Etcd3Client):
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
        client = etcd3.client(
            host=url_parts.hostname,
            port=url_parts.port,
        )
        # client = ETCDClient(
        #     ssl_verify=False,
        #     host=url_parts.hostname,
        #     port=url_parts.port,
        #     protocol="http",
        # )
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
        leaf = etcd_client().get_prefix(parse.quote(key))
        res = OrderedDict()
        for v, r in leaf:
            v = v.decode("utf-8")
            l = len(key)
            if not key.endswith("/"):
                l += 1
            k = r.key.decode("utf-8")[l:]
            res[k] = v
            if v is not None and len(v) > 0 and load_json:
                res[k] = json.loads(v)
        return res
    except EtcdKeyNotFound:
        return {}


def etcd_mkdir(key):
    try:
        return etcd_client().get(parse.quote(key))
    except EtcdKeyNotFound:
        return etcd_client().put(parse.quote(key), value=None, dir=True, prevExist=False)


def etcd_get(key, load_json=True, quiet=True):
    """获取单个key，

    Args:
        key ([type]): [description]
        load_json (bool, optional): [description]. Defaults to True.
        quiet (bool, optional): [description]. Defaults to True.

    Returns:
        [type]: [description]
    """
    r, _ = etcd_client().get(parse.quote(key))
    if r:
        res = r.decode("utf-8")
        if len(r) > 0 and load_json:
            res = json.loads(res)
    else:
        res = None
    if not quiet:
        raise EtcdKeyNotFound
    return res


def etcd_set(key, value):
    """向etcd添加key

    Args:
        key ([type]): [description]
        value ([type]): [description]
    """
    return etcd_client().put(parse.quote(key), value)


def etcd_delete(key):
    """删除指定key

    Args:
        key ([type]): [description]

    Returns:
        [type]: [description]
    """
    return etcd_client().delete(parse.quote(key))


def etcd_watch(key, timeout=0, recursive=None):
    while True:
        try:
            events_iterator, cancel = etcd_client().watch(parse.quote(key))
        except Exception as e:
            LOG.error("etcd_watch error: %s" % e)
            time.sleep(1)
        else:
            for i in events_iterator:
                return i


def etcd_exists(key):
    try:
        etcd_client().get(parse.quote(key))
        return True
    except EtcdKeyNotFound:
        return False


if __name__ == "__main__":
    # print(etcd_ls("/dap/proxy/router", load_json=False))
    # print(etcd_get(" /dap/proxy/router中/serving142e29e8-13bf-4c43-83e9-212120c0c851", load_json=False))
    # print(next(etcd_watch("/dap/proxy/router")))
    etcd_set("dddddddddddada", "dsadas")
    print(etcd_delete("dddddddddddadaq"))
