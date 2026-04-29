#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/3/14 上午10:26
"""
import logging
import threading
import time
import app.unit_tests.mock_broker_data as mock_broker_data
import random
from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route('/v2/catalog')
def catalog():
    return mock_broker_data.catalog


LOG = logging.getLogger(__name__)


# route configuration
@app.route('/v1/configuration', methods=["GET"])
def get_configuration():
    return jsonify({"AppDomain": "daocloud.io"}), 200


# route create
@app.route('/v1/route/<routeid>', methods=["POST"])
def create_reoute(routeid):
    import json
    data = json.loads(request.get_data())
    name = data.get("name")
    namespace = data.get("namespace")
    host = data.get('host')
    backend = data.get('backend', {})
    alternateBackends = data.get('alternateBackends', [])
    grayRelease = data.get('grayRelease', [])
    releaseKind = data.get('releaseKind')
    path = data.get('path', '/')

    mock_broker_data.DB[routeid] = {
        "name": name,
        "namespace": namespace,
        "host": host,
        "path": path,
        "backend": backend,
        "alternateBackends": alternateBackends,
        "grayRelease": grayRelease,
        "releaseKind": releaseKind,
        "creationTime": "123",
        "updateTime": "123"}
    return jsonify(mock_broker_data.DB[routeid]), 200


# route get
@app.route('/v1/route/<routeid>', methods=["GET"])
def get_route(routeid):
    return jsonify(mock_broker_data.DB[routeid]), 200


# route update
@app.route('/v1/route/<routeid>', methods=["PATCH"])
def update_route(routeid):
    import json
    data = request.get_data()
    mock_broker_data.DB[routeid] = json.loads(request.get_data().decode())
    return jsonify(mock_broker_data.DB[routeid]), 200


# route delete
@app.route('/v1/route/<routeid>', methods=["DELETE"])
def delete_route(routeid):
    return "{}", 200


# route confirm
@app.route('/v1/route/<routeid>/confirm', methods=["POST"])
def confirm_route(routeid):
    return jsonify(mock_broker_data.DB[routeid]), 200


# route cancel
@app.route('/v1/route/<routeid>/cancel', methods=["POST"])
def cancel_route(routeid):
    return jsonify(mock_broker_data.DB[routeid]), 200


# create instance
@app.route('/v2/service_instances/<instance_id>', methods=['PUT'])
def create_instance(instance_id):
    return jsonify({"dashboard_url": "http://csp-test.daocloud.io/"}), 201


# delete instance
@app.route('/v2/service_instances/<instance_id>', methods=['DELETE'])
def delete_instance(instance_id):
    return '{}', 200


@app.route('/v2/service_instances/<instance_id>/last_operation', methods=['GET'])
def last_operation(instance_id):
    return jsonify({"state": "succeeded"}), 200


@app.route('/v2/service_instances/<instance_id>/service_bindings/<binding_id>', methods=['PUT'])
def service_bindings(instance_id, binding_id):
    return jsonify({"credentials": "xxx"}), 200


@app.route('/')
def index():
    return 'mock broker', 200


# app
@app.route('/v1/application/<application_id>', methods=['POST'])
def create_application(application_id):
    data = request.get_json()
    applicationname = data.get('applicationname')
    replica = int(data.get('replica'))
    if application_id in mock_broker_data.DB:
        return jsonify({}), 409
    mock_broker_data.DB[application_id] = {
        "application": data,
        "pods": [{
            "containers": [
                applicationname,
                "haproxy"
            ],
            "message": "",
            "name": "{}-409169140-{}".format(applicationname, random.randint(0, 1000)),
            "status": "running"
        } for _ in range(0, replica)]
    }
    mock_broker_data.DB[application_id]['consoleurl'] = 'http://www.daocloud.io'
    mock_broker_data.DB[application_id]['grafanaurl'] = 'http://status.daocloud.io'
    mock_broker_data.DB[application_id]['application']['status'] = 'running'
    return jsonify(mock_broker_data.DB[application_id]), 200


@app.route('/v1/application/<application_id>', methods=['PATCH'])
def update_application(application_id):
    data = request.get_json()
    applicationname = data.get('applicationname')
    replica = int(data.get('replica'))
    if application_id not in mock_broker_data.DB:
        return jsonify({}), 404
    mock_broker_data.DB[application_id] = {
        "application": data,
        "pods": [{
            "containers": [
                applicationname,
                "haproxy"
            ],
            "message": "",
            "name": "{}-409169140-{}".format(applicationname, random.randint(0, 1000)),
            "status": "running"
        } for _ in range(0, replica)]
    }
    mock_broker_data.DB[application_id]['consoleurl'] = 'http://www.daocloud.io'
    mock_broker_data.DB[application_id]['grafanaurl'] = 'http://status.daocloud.io'
    mock_broker_data.DB[application_id]['application']['status'] = 'running'
    return jsonify(mock_broker_data.DB[application_id]), 200


@app.route('/v1/application/<application_id>', methods=['DELETE'])
def delete_application(application_id):
    if mock_broker_data.DB.get(application_id):
        del mock_broker_data.DB[application_id]
        return jsonify({}), 200
    else:
        return jsonify({}), 410


@app.route('/v1/application/<application_id>', methods=['GET'])
def application_get(application_id):
    if application_id not in mock_broker_data.DB:
        return jsonify({}), 404
    return jsonify(mock_broker_data.DB[application_id]), 200


@app.route('/v1/application/<application_id>/<action_name>', methods=['PUT'])
def application_action(application_id, action_name):
    if application_id not in mock_broker_data.DB:
        return jsonify({}), 404
    applicationname = mock_broker_data.DB[application_id].get('applicationname')
    replica = int(mock_broker_data.DB[application_id].get('replica'))
    if action_name == 'start':
        mock_broker_data.DB[application_id]['pods'] = [{
            "containers": [
                applicationname,
                "haproxy"
            ],
            "message": "",
            "name": "{}-409169140-{}".format(applicationname, random.randint(0, 1000)),
            "status": "running"
        } for _ in range(0, replica)]
        mock_broker_data.DB[application_id]['application']['status'] = 'running'
    else:
        mock_broker_data.DB[application_id]['pods'] = []
        mock_broker_data.DB[application_id]['application']['status'] = 'stoped'

    return jsonify({}), 200


class MyThread(threading.Thread):
    def run(self):
        app.run(host='0.0.0.0', port=8989, debug=False)


class ServiceBrokerAdapter(threading.Thread):
    def run(self):
        from brokers.servicebroker_adapter.servicebroker_adapter import create_app
        create_app().run(host='0.0.0.0', port=6000, debug=False)


class AppBroker(threading.Thread):
    def run(self):
        from brokers.app_broker.app_broker import create_app
        create_app().run(host='0.0.0.0', port=6001, debug=False)


class mock_broker():
    def check_server(self, host):
        import requests
        ok = False
        try:
            status_code = requests.get(host).status_code
            LOG.debug("status_code:%s", status_code)
            if status_code == 200:
                ok = True
        except Exception as e:
            LOG.info("wait service %s start ", host)
        return ok

    def wait_service_ok(self, host):
        LOG.info("wait service %s start.", host)
        ok = False
        while not ok:
            ok = self.check_server(host)
            time.sleep(1)
        LOG.info("wait service %s started ", host)

    def start(self):
        if not self.check_server("http://127.0.0.1:8989/"):
            LOG.info("start mock broker .")
            self.th = MyThread()
            self.th.daemon = True
            self.th.start()
        if not self.check_server("http://127.0.0.1:6000/"):
            LOG.info("start adapter .")
            self.servicebroker_adapter = ServiceBrokerAdapter()
            self.servicebroker_adapter.daemon = True
            self.servicebroker_adapter.start()
        if not self.check_server("http://127.0.0.1:6001/"):
            LOG.info("start broker .")
            self.app_broker = AppBroker()
            self.app_broker.daemon = True
            self.app_broker.start()

        self.wait_service_ok("http://127.0.0.1:8989/")
        self.wait_service_ok("http://127.0.0.1:6000/")
        self.wait_service_ok("http://127.0.0.1:6001/")

    def stop(self):
        try:
            self.stop()
        except:
            pass


if __name__ == '__main__':
    import os

    logging.basicConfig(level=logging.INFO)
    a = mock_broker()
    print("start")
    a.start()
    while os.getenv('MOCK_STOP', 'false') not in ('TRUE', '1', 'true'):
        time.sleep(60)
    print("stop")
    a.stop()
    print("stop ok")
