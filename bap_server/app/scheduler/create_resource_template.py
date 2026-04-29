# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/3/1 下午2:58
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
deployment_json = {
  "containers": [
    {
      "args": [
        ""
      ],
      "commands": [
        ""
      ],
      "envs": [
        {
          "name": "",
          "value": ""
        }
      ],
      "image": "",
      "mounts": [
        {
          "mount_path": "",
          "name": ""
        }
      ],
      "ports": [
        0
      ],
      "resource": {
        "limit": {
          "cpu": 0,
          "gpu": 0,
          "memory": 0
        },
        "request": {
          "cpu": 0,
          "gpu": 0,
          "memory": 0
        }
      },
      "work_dir": ""
    }
  ],
  "enable_service": True,
  "init_container": {
    "args": [
      ""
    ],
    "commands": [
      ""
    ],
    "envs": [
      {
        "name": "",
        "value": ""
      }
    ],
    "image": "",
    "mounts": [
      {
        "mount_path": "",
        "name": ""
      }
    ],
    "ports": [
      0
    ],
    "resource": {
      "limit": {
        "cpu": 0,
        "gpu": 0,
        "memory": 0
      },
      "request": {
        "cpu": 0,
        "gpu": 0,
        "memory": 0
      }
    },
    "work_dir": ""
  },
  "meta_info": {
    "callback_url": "",
    "namespace": "", # 租户名字
    "task_id": ""    # 任务ID
  },
  "name": "",        # 任务类型_任务ID
  "replicas": 0,
  "service_info": {  # enable_service为False时, service_info参数必须设置为None
    "port": [
      0
    ],
    "service_name": "",
    "target_port": [
      0
    ]
  },
  "volumes": [
    {
      "host_path": "",
      "name": ""
    }
  ]
}

job_json = {
  "containers": [
    {
      "args": [
        ""
      ],
      "commands": [
        ""
      ],
      "envs": [
        {
          "name": "",
          "value": ""
        }
      ],
      "image": "",
      "mounts": [
        {
          "mount_path": "",
          "name": ""
        }
      ],
      "ports": [
        0
      ],
      "resource": {
        "limit": {
          "cpu": 0,
          "gpu": 0,
          "memory": 0
        },
        "request": {
          "cpu": 0,
          "gpu": 0,
          "memory": 0
        }
      },
      "work_dir": ""
    }
  ],
  "enable_service": False,
  "job_id": "",             # 任务类型_task_id
  "meta_info": {
    "callback_url": "",     # 回调服务地址
    "namespace": "",        # 租户名字
    "task_id": ""           # 任务ID
  },
  "service_info": None,     # enable_service为False时, service_info需设置为None, 如需设置 参考deployment
  "volumes": [
    {
      "host_path": "",
      "name": ""
    }
  ]
}