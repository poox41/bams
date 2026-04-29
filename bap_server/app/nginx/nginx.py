import os

import pystache

from app.storage.etcd_store import *

ROUTER_DIRECTORY_PATH = "/dap/proxy/router"
RELOAD_NGINX_COMMAND = config.RELOAD_NGINX_COMMAND
NGINX_CONFIG_TEMPLATE_FILE = config.NGINX_CONFIG_TEMPLATE_FILE
NGINX_CONFIG_PATH = config.NGINX_CONFIG_PATH
NGINX_RELOAD_MAXIMUM_INTERVAL_TIME = config.NGINX_RELOAD_MAXIMUM_INTERVAL_TIME
API_BACKEND_PORT = config.API_BACKEND_PORT
UI_PORT = config.UI_PORT
PROMETHEUS_API = config.PROMETHEUS_API
DAP_MANAGER_SERVER_ADDRESS = config.DAP_MANAGER_SERVER_ADDRESS

JUPYTER_ROUTE_TEMPLATE = """location ^~ /{{path}}/ {
        proxy_redirect off;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Origin "";
        proxy_pass {{url}};
        proxy_http_version 1.1;
        proxy_connect_timeout 86400;
        proxy_read_timeout 86400;
        client_max_body_size 300m;
    }
    #__replace__"""


def get_url(id, is_jupyter=True):
    if config.ROUTE_MODEL == "ROUTE":
        if is_jupyter:
            return "/" + id + ("/lab" if config.USE_JUPYTERLAB else "") + "/?token=" + id
        else:
            return "/" + id
    else:
        return etcd_get(ROUTER_DIRECTORY_PATH + "/" + id, load_json=False) + (
            ("/" + id + ("/lab" if config.USE_JUPYTERLAB else "") + "/?token=" + id) if is_jupyter else ""
        )


def add_route_url(id, url):
    """
    将需要代理的url存到etcd,代理后的目录为 http://ip:port/<dir_path>/xxxx
    :param url:
    :param dir_path:
    :return:
    """
    key = ROUTER_DIRECTORY_PATH + "/" + id
    value = url
    # 由于set会覆盖etcd里存的值，即使值相同，也会触发监听事件，所以，先查询，如果相同，就不插入。
    old_value = etcd_get(key, load_json=False)
    if old_value != value:
        etcd_set(key=key, value=value)


def delete_router_url(id):
    """
    删除etcd中key为id的数据
    :param id:
    :return:
    """
    etcd_delete(key=ROUTER_DIRECTORY_PATH + "/" + id)


def delete_nginx_proxy(id):
    """
    删除domain的代理
    :param domain:
    :return:
    """
    etcd_delete(key=ROUTER_DIRECTORY_PATH + "/" + id)


def change_nginx_config():
    """
    生成nginx的配置文件,根据template 和 etcd里存放的域名与ip,port
    :return:
    """

    with open(NGINX_CONFIG_TEMPLATE_FILE, "r", encoding="utf-8") as config:
        ids = etcd_ls(key=ROUTER_DIRECTORY_PATH, load_json=False)
        route_context = config.read()
        parameters = {
            "API_BACKEND_PORT": API_BACKEND_PORT,
            "UI_PORT": UI_PORT,
            "PROMETHEUS_API": PROMETHEUS_API,
            "DAP_MANAGER_SERVER_ADDRESS": DAP_MANAGER_SERVER_ADDRESS,
        }
        route_context = pystache.render(route_context, parameters)
        for key in ids.keys():
            url = ids[key]
            # url 可能是None
            if url and key and url != "None":
                item = pystache.render(JUPYTER_ROUTE_TEMPLATE, {"path": key, "url": url})
                route_context = route_context.replace("#__replace__", item)

    with open(NGINX_CONFIG_PATH, "w", encoding="utf-8") as result:
        result.write(route_context)
        result.flush()


def nginx_reload():
    os.system(command=RELOAD_NGINX_COMMAND)


def watch_router():
    LOG.info("start watch router")
    while True:
        try:
            etcd_watch(key=ROUTER_DIRECTORY_PATH, recursive=True, timeout=NGINX_RELOAD_MAXIMUM_INTERVAL_TIME)
            # 有变化重新生成nginx.conf
            change_nginx_config()
            # 重新加载nginx配置
            nginx_reload()
            LOG.info("nginx reload")
        except Exception as e:
            LOG.exception(e)
