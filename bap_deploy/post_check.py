# -*- coding: utf-8 -*
import json
import sys
import time

import requests


def test_login(url):
    data = json.dumps({'username': 'admin', 'password': 'admin'})
    headers = {"Content-Type": "application/json"}
    r = requests.post(url + "/login", data=data, headers=headers)
    if r.status_code == 200:
        print("login dap is ok")
        token = "Bearer " + json.loads(r.text.encode("utf-8"))["token"]
        headers = {"Content-Type": "application/json", "Authorization": token}
        r = requests.get(url + "/user/spaces", headers=headers)
        if r.status_code == 200:
            space_id = json.loads(r.text.encode("utf-8"))[0]["id"]
            return token, space_id


def test_project(url, token, space_id):
    headers = {"Content-Type": "application/json", "Authorization": token}
    data = json.dumps({'name': 'project_test', 'description': 'test'})
    r = requests.post(url + "/spaces/" + space_id + "/projects", data=data, headers=headers)
    # test create project
    if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["name"] == "project_test" and \
            json.loads(r.text.encode("utf-8"))["description"] == "test":
        print("create project is ok")

        # test get project
        project_id = json.loads(r.text.encode("utf-8"))["id"]
        r = requests.get(url + "/spaces/" + space_id + "/projects/" + project_id,
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["id"] == project_id:
            print("get project is ok")

        # test list project
        r = requests.get(url + "/spaces/" + space_id + "/projects",
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))[0]["id"] == project_id:
            print("list project is ok")

        # update project
        data = json.dumps({'name': 'project_test1', 'description': 'test1'})
        r = requests.patch(url + "/spaces/" + space_id + "/projects/" + project_id, data=data,
                           headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["name"] == "project_test1" and \
                json.loads(r.text.encode("utf-8"))["description"] == "test1":
            print("update project is ok")

        # delete project
        r = requests.delete(url + "/spaces/" + space_id + "/projects/" + project_id,
                            headers=headers)
        if r.status_code == 200:
            print("delete project is ok")
        print("test project is ok ")
        return True
    else:
        print(" project cannot be created ")
        return False


def test_dataset(url, token, space_id):
    headers = {"Content-Type": "application/json", "Authorization": token}
    data = json.dumps({"data_type": "unstructured",
                       "description": "test",
                       "file_path": "/nfs/dap/data/dataset/unstructured/demo_dataset",
                       "import_method": "server",
                       "name": "dataset_test"})
    r = requests.post(url + "/spaces/" + space_id + "/datasets", data=data, headers=headers)
    # test create dataset
    if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["name"] == "dataset_test" and \
            json.loads(r.text.encode("utf-8"))["description"] == "test":
        print("create dataset is ok")

        # test get dataset
        dataset_id = json.loads(r.text.encode("utf-8"))["id"]
        r = requests.get(url + "/spaces/" + space_id + "/datasets/" + dataset_id,
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["id"] == dataset_id:
            print("get dataset is ok")

        # test list dataset
        r = requests.get(url + "/spaces/" + space_id + "/datasets",
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))[0]["id"] == dataset_id:
            print("list dataset is ok")

        # update dataset
        data = json.dumps({'name': 'dataset_test1', 'description': 'test1'})
        r = requests.patch(url + "/spaces/" + space_id + "/datasets/" + dataset_id, data=data,
                           headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["name"] == "dataset_test1" and \
                json.loads(r.text.encode("utf-8"))["description"] == "test1":
            print("update dataset is ok")

        # delete dataset
        r = requests.delete(url + "/spaces/" + space_id + "/datasets/" + dataset_id,
                            headers=headers)
        if r.status_code == 200:
            print("delete dataset is ok")
        print("test dataset is ok ")
        return True
    else:
        print(" dataset cannot be created ")
        return False


def test_annotation(url, token, space_id):
    headers = {"Content-Type": "application/json", "Authorization": token}
    data = json.dumps({"destination_path": "/nfs/dap/data/out_test",
                       "name": "annotation_test",
                       "source_path": "/nfs/dap/data/sfztest"})
    r = requests.post(url + "/spaces/" + space_id + "/annotation_task/manual", data=data, headers=headers)
    # test create annotation
    if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["name"] == "annotation_test" and \
            json.loads(r.text.encode("utf-8"))["source_path"] == "/nfs/dap/data/sfztest" and \
            json.loads(r.text.encode("utf-8"))["destination_path"] == "/nfs/dap/data/out_test":
        print("create annotation is ok")

        # test get annotation
        annotation_id = json.loads(r.text.encode("utf-8"))["id"]
        r = requests.get(url + "/spaces/" + space_id + "/annotation_task/manual/" + annotation_id,
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["id"] == annotation_id:
            print("get annotation is ok")

        # test list annotation
        r = requests.get(url + "/spaces/" + space_id + "/annotation_task/manual",
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))[0]["id"] == annotation_id:
            print("list annotation is ok")

        # get image url
        r = requests.get(url + "/spaces/" + space_id + "/annotation_task/manual/" + annotation_id + "1",
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["id"] == annotation_id and \
                json.loads(r.text.encode("utf-8"))["index"] == "1":
            print("get annotation image is ok")

        # cellection image
        data = json.dumps({'collected': 'True'})
        r = requests.patch(url + "/spaces/" + space_id + "/annotation_task/manual/" + annotation_id + "1", data=data,
                           headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["collected"] == "True":
            print("update annotation collection image is ok")

        # save annotation action
        data = json.dumps({"image_height": "315",
                           "image_path": "/nfs/dap/data/sfztest/14.jpg",
                           "image_width": "500",
                           "index": "2",
                           "line_color": [255, 0, 0],
                           "shapes": [
                               {"label": "name", "points": [[92, 36], [195, 36], [195, 72], [92, 72]],
                                "shape_type": "polygon"}]})
        r = requests.post(url + "/spaces/" + space_id + "/annotation_task/manual/" + annotation_id, data=data,
                          headers=headers)
        if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["image_height"] == "315" and \
                json.loads(r.text.encode("utf-8"))["image_path"] == "/nfs/dap/data/sfztest/14.jpg":
            print("save annotation  image is ok")

        # update annotation
        data = json.dumps({'name': 'annotation_test1'})
        r = requests.patch(url + "/spaces/" + space_id + "/annotation_task/manual/" + annotation_id, data=data,
                           headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["name"] == "annotation_test1":
            print("update annotation is ok")

        # delete annotation
        r = requests.delete(url + "/spaces/" + space_id + "/annotation_task/manual/" + annotation_id,
                            headers=headers)
        if r.status_code == 200:
            print("delete annotation is ok")
        print("test annotation is ok ")
        return True
    else:
        print(" annotation cannot be created ")
        return False


def get_demo_dataset(url, token, space_id):
    headers = {"Content-Type": "application/json", "Authorization": token}
    r = requests.get(url + "/spaces/" + space_id + "/datasets",
                     headers=headers)
    datasets = json.loads(r.text.encode("utf-8"))
    for dataset in datasets:
        if dataset["name"] == "dataset_demo":
            return dataset["id"]


def test_algorithm(url, token, space_id):
    headers = {"Content-Type": "application/json", "Authorization": token}
    data = json.dumps({
        "description": "test",
        "name": "algorithm"
    })
    r = requests.post(url + "/spaces/" + space_id + "/algorithm", data=data, headers=headers)
    # test create algorithm
    if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["name"] == "algorithm" and \
            json.loads(r.text.encode("utf-8"))["description"] == "test":
        print("create algorithm is ok")

        # test get algorithm
        algorithm_id = json.loads(r.text.encode("utf-8"))["id"]
        r = requests.get(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id,
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["id"] == algorithm_id:
            print("get algorithm is ok")

        # test list algorithm
        r = requests.get(url + "/spaces/" + space_id + "/algorithm",
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))[0]["id"] == algorithm_id:
            print("list algorithm is ok")

        # update algorithm
        data = json.dumps({'name': 'algorithm1', 'description': 'test1'})
        r = requests.patch(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id, data=data,
                           headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["id"] == "algorithm_id":
            print("update algorithm is ok")

        # test create algorithm_workbench
        dataset_id = get_demo_dataset(url, token, space_id)
        data = json.dumps({
            "command": "python tensorflow_mnist.py --ps_hosts=$(PS_HOSTS) --worker_hosts=$(WORKER_HOSTS) --job_name=$(JOB_NAME) --task_index=$(TASK_INDEX)",
            "data_in_container_path": "/dataset",
            "dataset_id": dataset_id,
            "framework_id": "0",
            "gpu_share": "false",
            "output_path": "/output",
            "resource_id": "1",
            "slave_count": "1"
        })
        r = requests.post(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id + "/workbench", data=data,
                          headers=headers)
        if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["algorithm_id"] == "algorithm_id":
            print("create algorithm_workbench is ok")

        # test get algorithm_workbench
        r = requests.get(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id + "/workbench",
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["algorithm_id"] == algorithm_id:
            print("get algorithm_workbench is ok")

        # test release algorithm
        r = requests.get(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id + "/release",
                         headers=headers)
        if r.status_code == 200:
            print("release algorithm is ok")

        # test stop algorithm_workbench
        data = json.dumps({
            "command": "python tensorflow_mnist.py --ps_hosts=$(PS_HOSTS) --worker_hosts=$(WORKER_HOSTS) --job_name=$(JOB_NAME) --task_index=$(TASK_INDEX)",
            "data_in_container_path": "/dataset",
            "dataset_id": dataset_id,
            "framework_id": "0",
            "gpu_share": "false",
            "output_path": "/output",
            "resource_id": "1",
            "slave_count": "1",
            "status": "stop"
        })
        r = requests.patch(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id + "/workbench", data=data,
                           headers=headers)
        if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["algorithm_id"] == "algorithm_id":
            print("stop algorithm_workbench is ok")

        time.sleep(10)

        # test running algorithm_workbench
        data = json.dumps({
            "command": "python tensorflow_mnist.py --ps_hosts=$(PS_HOSTS) --worker_hosts=$(WORKER_HOSTS) --job_name=$(JOB_NAME) --task_index=$(TASK_INDEX)",
            "data_in_container_path": "/dataset",
            "dataset_id": dataset_id,
            "framework_id": "0",
            "gpu_share": "false",
            "output_path": "/output",
            "resource_id": "1",
            "slave_count": "1",
            "status": "running"
        })
        r = requests.patch(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id + "/workbench", data=data,
                           headers=headers)
        if r.status_code == 200:
            print("run algorithm_workbench is ok")

        # delete algorithm
        r = requests.delete(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id,
                            headers=headers)
        if r.status_code == 200:
            print("delete algorithm is ok")
        print("test algorithm is ok ")
        return True
    else:
        print(" algorithm cannot be created ")
        return False


def get_test_project(url, token, space_id):
    headers = {"Content-Type": "application/json", "Authorization": token}
    data = json.dumps({'name': 'project_test', 'description': 'test'})
    r = requests.post(url + "/spaces/" + space_id + "/projects", data=data, headers=headers)
    project_id = json.loads(r.text.encode("utf-8"))["id"]
    return project_id


def get_algorithm_dataset(url, token, space_id, dataset_id):
    """
    create algorithm and algorithm_workbench
    :param url:
    :param token:
    :param space_id:
    :param dataset_id:
    :return:
    """
    headers = {"Content-Type": "application/json", "Authorization": token}
    data = json.dumps({
        "description": "test",
        "name": "algorithm"
    })
    r = requests.post(url + "/spaces/" + space_id + "/algorithm", data=data, headers=headers)
    if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["name"] == "algorithm" and \
            json.loads(r.text.encode("utf-8"))["description"] == "test":
        algorithm_id = json.loads(r.text.encode("utf-8"))["id"]

        dataset_id = get_demo_dataset(url, token, space_id)
        data = json.dumps({
            "command": "python tensorflow_mnist.py --ps_hosts=$(PS_HOSTS) --worker_hosts=$(WORKER_HOSTS) --job_name=$(JOB_NAME) --task_index=$(TASK_INDEX)",
            "data_in_container_path": "/dataset",
            "dataset_id": dataset_id,
            "framework_id": "0",
            "gpu_share": "false",
            "output_path": "/output",
            "resource_id": "1",
            "slave_count": "1"
        })
        r = requests.post(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id + "/workbench", data=data,
                          headers=headers)
        if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["algorithm_id"] == algorithm_id:
            time.sleep(60)
            r = requests.get(url + "/spaces/" + space_id + "/algorithm/" + algorithm_id + "/release",
                             headers=headers)
            if r.status_code == 200 and json.loads(r.text.encode("utf-8")):
                algorithm_version_id = json.loads(r.text.encode("utf-8"))["id"]
                return algorithm_id, algorithm_version_id
    return False, False


def delete_project(url, token, space_id, project_id):
    headers = {"Content-Type": "application/json", "Authorization": token}
    r = requests.delete(url + "/spaces/" + space_id + "/projects/" + project_id,
                        headers=headers)
    if r.status_code == 200:
        pass


def delete_algorithm(url, token, space_id, project_id):
    headers = {"Content-Type": "application/json", "Authorization": token}
    r = requests.delete(url + "/spaces/" + space_id + "/algorithm/" + project_id,
                        headers=headers)
    if r.status_code == 200:
        pass


def test_train(url, token, space_id):
    project_id = get_test_project(url, token, space_id)
    dataset_id = get_demo_dataset(url, token, space_id)
    algorithm_id, algorithm_version_id = get_algorithm_dataset(url, token, space_id, dataset_id)
    if not algorithm_id or not algorithm_version_id:
        return False

    headers = {"Content-Type": "application/json", "Authorization": token}
    data = json.dumps({
        "action": "run",
        "algorithm_id": algorithm_id,
        "algorithm_version_id": algorithm_version_id,
        "container_configuration": "1",
        "container_number": "1",
        "dataset_file_path": "/dataset",
        "dataset_id": dataset_id,
        "framework_id": "0",
        "gpu_share": "false",
        "name": "train",
        "output_result_path": "/output",
        "priority_name": "dap-high-priority",
        "run_command": "python tensorflow_mnist.py --ps_hosts=$(PS_HOSTS) --worker_hosts=$(WORKER_HOSTS) --job_name=$(JOB_NAME) --task_index=$(TASK_INDEX)"
    })
    r = requests.post(url + "/spaces/" + space_id + "/projects/" + project_id + "/trains", data=data, headers=headers)
    # test create train
    if r.status_code == 201 and json.loads(r.text.encode("utf-8"))["name"] == "train":
        print("create train is ok")

        # test get train
        train_id = json.loads(r.text.encode("utf-8"))["id"]
        r = requests.get(url + "/spaces/" + space_id + "/projects/" + project_id + "/trains/" + train_id,
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["id"] == train_id:
            print("get train is ok")
        train_id = json.loads(r.text.encode("utf-8"))["id"]

        # test list train
        r = requests.get(url + "/spaces/" + space_id + "/projects/" + project_id + "/trains",
                         headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))[0]["id"] == train_id:
            print("list train is ok")
        time.sleep(10)

        # test get train log
        r = requests.get(
            url + "/spaces/" + space_id + "/projects/" + project_id + "/trains/" + train_id + "/train_logs",
            headers=headers)
        if r.status_code == 200:
            print("get train is ok")

        # update train
        data = json.dumps({'action': 'stop'})
        r = requests.patch(url + "/spaces/" + space_id + "/projects/" + project_id + "/trains/" + train_id, data=data,
                           headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["name"] == "train":
            print("stop train is ok ")
        time.sleep(30)

        data = json.dumps({'action': 'restart'})
        r = requests.patch(url + "/spaces/" + space_id + "/projects/" + project_id + "/trains/" + train_id, data=data,
                           headers=headers)
        if r.status_code == 200 and json.loads(r.text.encode("utf-8"))["name"] == "train":
            print("restart train is ok")
        time.sleep(30)

        # delete train
        r = requests.delete(url + "/spaces/" + space_id + "/projects/" + project_id + "/trains/" + train_id,
                            headers=headers)
        if r.status_code == 200:
            print("delete train is ok")
        print("test train is ok ")

        # delete project,algorithm
        delete_project(url, token, space_id, project_id)
        delete_algorithm(url, token, space_id, algorithm_id)
        return True
    else:
        print(" train cannot be created ")
        return False


def post_check(test_ip_port):
    """
    check当前环境是否ready
    :return:
    """

    token, space_id = test_login(test_ip_port)
    project_result = test_project(test_ip_port, token, space_id)
    dataset_result = test_dataset(test_ip_port, token, space_id)
    annotation_result = test_annotation(test_ip_port, token, space_id)
    algorithm_result = test_algorithm(test_ip_port, token, space_id)
    train_result = test_train(test_ip_port, token, space_id)
    result_dic = {"project_result": project_result, "dataset_result": dataset_result,
                  "annotation_result": annotation_result, "algorithm_result": algorithm_result,
                  "train_result": train_result}
    for key, value in result_dic.items():
        if not value:
            print("test %s is failed" % key)


if __name__ == '__main__':
    test_ip_port = sys.argv[1] + "/v1"
    # test_ip_port = "http://192.168.130.21:8081" + "/v1"
    post_check(test_ip_port)
