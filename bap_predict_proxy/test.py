import json, random
import requests, time
import threading

# def u():
#     res1 = requests.put("http://127.0.0.1:8080/v1/demo/dad", json={"name": "dad", "description": "30"}).json()
#     res3 = requests.get("http://127.0.0.1:8080/v1/demo").json()
#     print("u", res3)
    
# def s():
#     res2 = requests.get("http://127.0.0.1:8080/v1/demo").json()
#     print("s", res2)

# t1 = threading.Thread(target=u)
# t2 = threading.Thread(target=s)

# t1.start()
# t2.start()
# t1.join()
# t2.join()

def check_result():
    for a in range(100):
        node_id = random.randint(1, 100)
        video_time = random.randint(1, 100)
        print(f'node_id:{node_id}, video_time:{video_time}')
        url = f'http://127.0.0.1:8080/v1/demo/dad'
        ret = requests.post(url=url, timeout=10, json={"name": "dad", "description": node_id})
        ret_json_update = ret.json()
        print(f'{time.time()} ret_json_update:{ret_json_update}')
        get_node_id = -1
        while get_node_id != node_id:
            url = f'http://127.0.0.1:8080/v1/demo'
            ret = requests.get(url=url, timeout=10)
            ret_json_get = ret.json()
            print(f'{time.time()} ret_json_get:{ret_json_get}\n')
            get_node_id = int(ret_json_get['data'][0]['description'])
            if get_node_id != node_id:
                print(f'------------------------------------------------{a}{get_node_id}{node_id}')
    return None

check_result()