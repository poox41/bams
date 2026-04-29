import os

from flask import Response
from prometheus_client import ProcessCollector, generate_latest

ProcessCollector(namespace='csp', pid=lambda: os.getpid()).collect()


def get_metrics():
    return Response(generate_latest(), mimetype="text/plain")
