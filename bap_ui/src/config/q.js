/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-08 17:59:43
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-09 16:19:45
 */
LIST: [
  {
    "title": "监控看板",
    "code": "monitorBoard",
    "class": "icon-jiankongkanban",
    "child": [
      {
        "name": "集群概览",
        "class": "icon-jiqun",
        "code": "Homepage",
      },
      {
        "name": "节点监控",
        "class": "icon-jiedian",
        "code": "NodeOverview",
      },
      {
        "name": "GPU监控",
        "class": "icon-GPU",
        "code": "GpuOverview",
      },
    ],
  },
  {
    "title": "数据集管理中心",
    "code": "dataSetCenter",
    "class": "icon-shuju",
    "child": [
      {
        "name": "文件管理",
        "class": "icon-wenjianguanli",
        "code": "FileManage",
      },
      {
        "name": "数据工作区",
        "class": "icon-gongzuoqu",
        "code": "DataWorkSpaceList",
        "button":[
          {
            "name":"新建",
            "accessCode":"create"
          },
          {
            "name":"详情",
            "accessCode":"detail"
          },
          {
            "name":"详情管理",
            "accessCode":"detailManage"
          },
          {
            "name":"删除",
            "accessCode":"delete"
          },
        ],
      },
      {
        "name":"数据集",
        "class": "icon-shujuji",
        "code": "DatasetList",
        "button":[
          {
            "name":"新建",
            "accessCode":"create"
          },
          {
            "name":"详情",
            "accessCode":"detail"
          },
          {
            "name":"详情管理",
            "accessCode":"detailManage"
          },
          {
            "name":"删除",
            "accessCode":"delete"
          },
          {
            "name":"版本操作",
            "accessCode":"operate"
          }
        ],
      },
      {
        "name": "标签组",
        "class": "icon-biaoqianzu",
        "code": "TagList",
        "button":[
          {
            "name":"新建",
            "accessCode":"create"
          },
          {
            "name":"详情",
            "accessCode":"detail"
          },
          {
            "name":"详情管理",
            "accessCode":"detailManage"
          },
          {
            "name":"删除",
            "accessCode":"delete"
          },
        ],
      },
      {
        "name": "协作标注任务",
        "class": "icon-biaozhurenwu",
        "code": "TeamAnnotationTaskList",
        "button":[
          {
            "name":"详情",
            "accessCode":"detail"
          },
          {
            "name":"详情管理",
            "accessCode":"detailManage"
          },
        ]
      },
    ],
  },
  {
    "title": "模型开发中心",
    "code": "modelDevelopCenter",
    "class": "icon-moxingkaifa",
    "child": [
      {
        "name": "算法开发",
        "class": "icon-suanfa",
        "code": "AlgorithmList",
        "button":[
          {
            "name":"新建",
            "accessCode":"create"
          },
          {
            "name":"编辑",
            "accessCode":"edit"
          },
          {
            "name":"详情",
            "accessCode":"detail"
          },
          {
            "name":"详情管理",
            "accessCode":"detailManage"
          },
          {
            "name":"删除",
            "accessCode":"delete"
          },
        ]
      },
      {
        "name": "模型训练",
        "class": "icon-moxingxunlian",
        "code": "ProjectList",
        "button":[
          {
            "name":"新建",
            "accessCode":"create"
          },
          {
            "name":"编辑",
            "accessCode":"edit"
          },
          {
            "name":"详情",
            "accessCode":"detail"
          },
          {
            "name":"详情管理",
            "accessCode":"detailManage"
          },
          {
            "name":"删除",
            "accessCode":"delete"
          },
        ]
      },
    ],
  },
  {
    "title": "模型仓库中心",
    "code": "modelStoreCenter",
    "class": "icon-moxingcangku",
    "child": [
      {
        "name": "模型服务",
        "class": "icon-moxingfuwu",
        "code": "ServingList",
        "button":[
          {
            "name":"新建",
            "accessCode":"create"
          },
          {
            "name":"编辑",
            "accessCode":"edit"
          },
          {
            "name":"详情",
            "accessCode":"detail"
          },
          {
            "name":"详情管理",
            "accessCode":"detailManage"
          },
          {
            "name":"删除",
            "accessCode":"delete"
          },
        ],
      },
      {
        "name": "模型压缩",
        "class": "icon-moxingyasuo",
        "code": "ModelCompression",
        "button":[
          {
            "name":"新建",
            "accessCode":"create"
          },
          {
            "name":"编辑",
            "accessCode":"edit"
          },
          {
            "name":"详情",
            "accessCode":"detail"
          },
          {
            "name":"详情管理",
            "accessCode":"detailManage"
          },
          {
            "name":"删除",
            "accessCode":"delete"
          },
        ],
      }
    ],
  },
  {
    "title": "系统设置",
    "code": "systemCenter",
    "class": "icon-xitong",
    "child": [
      {
        "name": "租户管理",
        "class": "icon-zuhu",
        "code": "SpaceManage",
        "button":[
          {
            "name":"租户管理",
            "accessCode":"spaceManage"
          },
          {
            "name":"管理成员",
            "accessCode":"memberManage"
          },
        ],
        "isPublic": false,
      },
      {
        "name": "用户管理",
        "class": "icon-yonghu",
        "code": 'UserManage',
        "button":[
          {
            "name":"新建",
            "accessCode":"create"
          },
          {
            "name":"编辑",
            "accessCode":"edit"
          },
          {
            "name":"禁用",
            "accessCode":"delete"
          },
        ],
        "isPublic": false,
      },
      {
        "name": '版本信息',
        "class": "icon-banben",
        "code": "VersionInfo",
        "isPublic": true,
      }
    ],
  },
],