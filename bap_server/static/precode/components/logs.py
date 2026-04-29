import functools
import logging
import os

from contextlib import redirect_stdout

RESULT_PATH = "/workspace/log"


def log_and_status_wrap(component_id):
    """
    日志和状态包装
    :component_id: 组件id
    desc:
        关于日志： 在RESULT_PATH下会有组件文件 {组件id}.log 文件
        关于状态：
            1. 组件运行时,在RESULT_PATH下会存在 {component_id}.start.flag 文件,只有一个状态值
                RUNNING: 运行中
            2. 组件运行结束时,在RESULT_PATH下会存在 {component_id}.stop.flag 文件，同时包含两种状态
                SUCCESS: 运行成功
                FAILED: 运行失败
    """

    def wrap(func):
        @functools.wraps(func)
        def _wrap(*args, **kwargs):
            f_log = logging.FileHandler(os.path.join(RESULT_PATH, f"{component_id}.log"), "w")
            logging.getLogger().addHandler(f_log)
            logging.info(f"----------------- START RUNNING COMPONENT {component_id} -----------------\n")
            with redirect_stdout(f_log.stream):
                set_start_flag(component_id)
                try:
                    res = func(*args, **kwargs)
                except Exception as e:
                    logging.info("RUNNING ERROR: {}\n".format(str(e)))
                    set_done_flag(component_id, "FAILED")
                    raise e
                else:
                    set_done_flag(component_id, "SUCCESS")
                finally:
                    logging.info(f"----------------- END RUNNING COMPONENT {component_id} -----------------\n")
                    logging.getLogger().removeHandler(f_log)
            return res

        return _wrap

    return wrap


def set_start_flag(component_id):
    """
    设置组件运行开始标志
    """
    with open(os.path.join(RESULT_PATH, f"{component_id}.start.flag"), "w") as f:
        f.write("RUNNING")


def set_done_flag(component_id, status):
    """
    设置组件运行结束标志
    """
    with open(os.path.join(RESULT_PATH, f"{component_id}.done.flag"), "w") as f:
        f.write(status)
