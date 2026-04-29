# -*- coding: utf-8 -*
import commands
import re
import sys


def check_docker_version(docker_info):
    """
    检查当前环境的docker版本大于等于min_version_list ps:17.03.2
    :param docker_info:
    :return:
    """
    min_version_list = [17, 03, 2]
    if int(docker_info[15:17]) == min_version_list[0] and int(docker_info[18:20]) == min_version_list[1] and int(
            docker_info[21:22]) >= min_version_list[2]:
        result = True
    elif int(docker_info[15:17]) == min_version_list[0] and int(docker_info[18:20]) > min_version_list[1]:
        result = True
    elif int(docker_info[15:17]) > min_version_list[0]:
        result = True
    else:
        result = False
    return result


def check_nvidia_status(nvidia_info):
    if "nvidia-smi" in nvidia_info:
        return False
    return True


def check_nvidia_docker_status(nvidia_docker_info, docker_version):
    """
    检查docker版本和nvidia_docker版本是否一致
    :param nvidia_docker_info:
    :param docker_version:
    :return:
    """
    nvidia_docker_version = nvidia_docker_info[nvidia_docker_info.find(".ce") - 7:nvidia_docker_info.find(".ce")]
    if nvidia_docker_version == docker_version:
        return True
    else:
        return False


def pre_check(env_info):
    status, docker_output = commands.getstatusoutput('docker --version')
    docker_result = check_docker_version(docker_output)
    if docker_result:
        print("docker is ok")
    else:
        print("docker is not ready")

    status, output = commands.getstatusoutput('nvidia-smi')
    nvidia_result = check_nvidia_status(output)
    if nvidia_result:
        print("nvidia is ok ")
    else:
        print("nvidia is not ready")

    status, output = commands.getstatusoutput('yum list |grep @nvidia-docker')
    if env_info == "gpu":
        nvidia_docker_result = check_nvidia_docker_status(output, docker_output[15:22])
        if nvidia_docker_result:
            print("nvidia-docker is ok ")
        else:
            print("nvidia-docker is not ready")

        if docker_result and nvidia_result and nvidia_docker_result:
            print("environment is ready")
        else:
            print("environment is not ready")
    else:
        if docker_result:
            print("environment is ready")
        else:
            print("environment is not ready")


if __name__ == '__main__':
    env_info = sys.argv[1]
    pre_check(env_info)
