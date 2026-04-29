import time
from queue import Queue

queue = Queue()


class BackTask:
    __instance = None

    def __init__(self, queue):
        self.task_queue = queue

    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            obj = object.__new__(cls)
            cls.__instance = obj
        return cls.__instance


def put_back_func(f):
    BackTask(queue).task_queue.put(f)


def back_func():
    while True:
        func = BackTask(queue).task_queue.get()
        func()
