/**
 * localStorage item keys
 */
export const LS_KYES = {
  // user basic info
  USER: 'USER_INFO',
  // auth token
  TOKEN: 'AUTH_TOKEN',
  // spaces
  SPACES: 'SPACES',
  // space
  SPACE: 'SPACE',
  // project
  PROJECT: 'PROJECT',
  // activeName
  ACTIVE: 'ACTIVE',
  // bread
  BREAD: 'BREAD',
  // permission
  PERMISSION: 'PERMISSION',
  FILESYSTEM_PERMISSION: 'FILESYSTEM_PERMISSION',
  // TENANT
  TENANT: 'TENANT',
  ERRORINFO: 'ERRORINFO',
};

// 数据集类型常量
export const DATASET_TYPE = {
  STRUCTURE: 'structured',
  UNSTRUCTURE: 'unstructured',
};

// 数据类型
export const NEW_DATA_TYPE = {
  IMAGE: 'image',
  TEXT: 'text',
};
// 数据集类型
export const NEW_DATASET_TYPE = {
  TRAIN: 'train',
  VALID: 'valid',
  TEST: 'test',
};
// 标注类型
export const ANNOTATION_TYPE = {
  IMG_DETECT: 'img_detect',
  IMG_CLASSIFICATION: 'img_classification',
  TEXT_DETECT: 'text_detect',
  TEXT_CLASSIFICATION: 'text_classification',
};

// 训练状态常量集合表(后端可能返回的所有训练状态)
export const TRAIN_TYPE = {
  FAIL: 'failed',
  DONE: 'completed',
  RUN: 'running',
  READY: 'ready',
  STOP: 'stopping',
  CREATE: 'creating',
  PENDING: 'pending',
  INSUFFICIENT: 'insufficient',
};

// 算法工作台状态常量集合表（后端可能返回的所有算法工作台状态）
export const WORKBENCH_TYPE = {
  RUNNING: 'running',
  CREATING: 'creating',
  STOP: 'stop',
  FAIL: 'fail',
  INSUFFICIENT: 'insufficient',
};

// 服务状态常量集合表（后端可能返回的所有服务状态）
export const SERVING_TYPE = {
  RUNNING: 'running',
  CREATING: 'creating',
  STOP: 'stop',
  FAIL: 'fail',
  INSUFFICIENT: 'insufficient',
};

// 所有列表页均有两个展示模式
export const DISPLAY_MODE = {
  GRID: 'GRID',
  LIST: 'LIST',
};

// 左侧导航栏列表-租户
export const MENU_LIST = {
  LIST: [
    {
      title: '数据集管理中心',
      code: 'dataSetCenter',
      class: 'icon-shuju',
      child: [
        {
          name: "文件管理",
          class: "icon-wenjianguanli",
          code: "FileManage",
        },
        {
          name: "数据工作区",
          class: "icon-gongzuoqu",
          code: "DataWorkSpaceList",
          button: [
            {
              name: "新建",
              accessCode: "create"
            },
            {
              name: "详情",
              accessCode: "detail"
            },
            {
              name: "详情管理",
              accessCode: "detailManage"
            },
            {
              name: "删除",
              accessCode: "delete"
            },
          ],
        },
        {
          name: "数据集",
          class: "icon-shujuji",
          code: "DatasetList",
          button: [
            {
              name: "新建",
              accessCode: "create"
            },
            {
              name: "详情",
              accessCode: "detail"
            },
            {
              name: "详情管理",
              accessCode: "detailManage"
            },
            {
              name: "删除",
              accessCode: "delete"
            },
            {
              name: "版本操作",
              accessCode: "operate"
            }
          ],
        },
        {
          name: "标签组",
          class: "icon-biaoqianzu",
          code: "TagList",
          button: [
            {
              name: "新建",
              accessCode: "create"
            },
            {
              name: "详情",
              accessCode: "detail"
            },
            {
              name: "详情管理",
              accessCode: "detailManage"
            },
            {
              name: "删除",
              accessCode: "delete"
            },
          ],
        },
        {
          name: "协作标注任务",
          class: "icon-biaozhurenwu",
          code: "TeamAnnotationTaskList",
          button: [
            {
              name: "详情",
              accessCode: "detail"
            },
            {
              name: "详情管理",
              accessCode: "detailManage"
            },
          ]
        },
      ],
    },
    {
      title: "模型开发中心",
      code: "modelDevelopCenter",
      class: "icon-moxingkaifa",
      child: [
        {
          name: "算法开发",
          class: "icon-suanfa",
          code: "AlgorithmList",
          button: [
            {
              name: "新建",
              accessCode: "create"
            },
            {
              name: "编辑",
              accessCode: "edit"
            },
            {
              name: "详情",
              accessCode: "detail"
            },
            {
              name: "详情管理",
              accessCode: "detailManage"
            },
            {
              name: "删除",
              accessCode: "delete"
            },
          ]
        },
        {
          name: "模型训练",
          class: "icon-moxingxunlian",
          code: "ProjectList",
          button: [
            {
              name: "新建",
              accessCode: "create"
            },
            {
              name: "编辑",
              accessCode: "edit"
            },
            {
              name: "详情",
              accessCode: "detail"
            },
            {
              name: "详情管理",
              accessCode: "detailManage"
            },
            {
              name: "删除",
              accessCode: "delete"
            },
          ]
        },
      ],
    },
    {
      title: "模型仓库中心",
      code: "modelStoreCenter",
      class: "icon-moxingcangku",
      child: [
        {
          name: "模型服务",
          class: "icon-moxingfuwu",
          code: "ServingList",
          button: [
            {
              name: "新建",
              accessCode: "create"
            },
            {
              name: "编辑",
              accessCode: "edit"
            },
            {
              name: "详情",
              accessCode: "detail"
            },
            {
              name: "详情管理",
              accessCode: "detailManage"
            },
            {
              name: "删除",
              accessCode: "delete"
            },
          ],
        },
        {
          name: "模型压缩",
          class: "icon-moxingyasuo",
          code: "ModelCompression",
          button: [
            {
              name: "新建",
              accessCode: "create"
            },
            {
              name: "编辑",
              accessCode: "edit"
            },
            {
              name: "详情",
              accessCode: "detail"
            },
            {
              name: "详情管理",
              accessCode: "detailManage"
            },
            {
              name: "删除",
              accessCode: "delete"
            },
          ],
        }
      ],
    },
    {
      title: '系统设置',
      code: 'systemCenter',
      class: 'icon-xitong',
      second: [
        // {
        //   name: '外观定制',
        //   code: 'SkinCustom',
        // },
        // {
        //   name: '授权管理',
        //   code: 'AuthManage',
        // },
        // {
        //   name: '租户管理',
        //   class: 'icon-zuhu',
        //   code: 'SpaceManage',
        //   isPublic: false,
        // },
        {
          name: "用户管理",
          class: "icon-yonghu",
          code: 'UserManage',
          button: [
            {
              name: "新建",
              accessCode: "create"
            },
            {
              name: "编辑",
              accessCode: "edit"
            },
            {
              name: "禁用",
              accessCode: "delete"
            },
          ],
          isPublic: false,
        },
        {
          name: '版本信息',
          class: "icon-banben",
          code: "VersionInfo",
          isPublic: true,
        }
      ]
    },
    {
    title: "租户设置",
    code: "tenantManagement",
    class: "icon-zuhu",
    child: [
      {
        name: "成员管理",
        class: "icon-yonghu",
        code: "MembersManagement",
        button: [
          {
            name: "编辑",
            accessCode: "edit"
          },
          {
            name: "删除",
            accessCode: "delete"
          },
        ],
      },

    ],
  },
      ],
  // LIST: [
  //   {
  //     title: '监控看板',
  //     code: 'monitorBoard',
  //     class: 'icon-jiankongkanban',
  //     second: [
  //       {
  //         name: '集群概览',
  //         class: 'icon-jiqun',
  //         code: 'Homepage',
  //       },
  //       {
  //         name: '节点监控',
  //         class: 'icon-jiedian',
  //         code: 'NodeOverview',
  //       },
  //       {
  //         name: 'GPU监控',
  //         class: 'icon-GPU',
  //         code: 'GpuOverview',
  //       },
  //     ],
  //   },
  //   {
  //     title: '数据集管理中心',
  //     code: 'dataSetCenter',
  //     class: 'icon-shuju',
  //     second: [
  //       {
  //         name: '文件管理',
  //         class: 'icon-wenjianguanli',
  //         code: 'FileManage',
  //       },
  //       {
  //         name: '数据工作区',
  //         class: 'icon-gongzuoqu',
  //         code: 'DataWorkSpaceList',
  //       },
  //       {
  //         name: '数据集',
  //         class: 'icon-shujuji',
  //         code: 'DatasetList',
  //       },
  //       {
  //         name: '标签组',
  //         class: 'icon-biaoqianzu',
  //         code: 'TagList',
  //       },
  //       // {
  //       //   name: '图像特征增强',
  //       //   class: 'icon-card',
  //       //   code: 'ImageList',
  //       // },
  //       // {
  //       //   name: '数据标注',
  //       //   class: 'icon-kanban',
  //       //   code: 'ManualAnnotationList',
  //       // },
  //       {
  //         name: '协作标注任务',
  //         class: 'icon-biaozhurenwu',
  //         code: 'TeamAnnotationTaskList',
  //       },
  //     ],
  //   },
  //   {
  //     title: '模型开发中心',
  //     code: 'modelDevelopCenter',
  //     class: 'icon-moxingkaifa',
  //     second: [
  //       {
  //         name: '算法开发',
  //         class: 'icon-suanfa',
  //         code: 'AlgorithmList',
  //       },
  //       {
  //         name: '模型训练',
  //         class: 'icon-moxingxunlian',
  //         code: 'ProjectList',
  //       },
  //     ],
  //   },
  //   {
  //     title: '模型仓库中心',
  //     code: 'modelStoreCenter',
  //     class: 'icon-moxingcangku',
  //     second: [
  //       {
  //         name: '模型服务',
  //         class: 'icon-moxingfuwu',
  //         code: 'ServingList',
  //       },
  //       {
  //         name: '模型压缩',
  //         class: 'icon-moxingyasuo',
  //         code: 'ModelCompression',
  //       }
  //     ],
  //   },
  //   {
  //     title: '系统设置',
  //     code: 'systemCenter',
  //     class: 'icon-xitong',
  //     second: [
  //       // {
  //       //   name: '外观定制',
  //       //   code: 'SkinCustom',
  //       // },
  //       // {
  //       //   name: '授权管理',
  //       //   code: 'AuthManage',
  //       // },
  //       {
  //         name: '租户管理',
  //         class: 'icon-zuhu',
  //         code: 'SpaceManage',
  //         isPublic: false,
  //       },
  //       {
  //         name: '用户管理',
  //         class: 'icon-yonghu',
  //         code: 'UserManage',
  //         isPublic: false,
  //       },
  //       {
  //         name: '个人信息',
  //         class: 'icon-geren',
  //         code: 'Personage',
  //         isPublic: true,
  //       },
  //       {
  //         name: '版本信息',
  //         class: 'icon-banben',
  //         code: 'VersionInfo',
  //         isPublic: true,
  //       }
  //     ],
  //   },
  // ],
};
// 左侧导航栏列表-管理员
export const ADMIN_MENU_LIST = {
  LIST: [
    {
      name: '监控看板',
      route_name: 'monitorBoard',
      id: '99',
      icon_class: 'icon-jiankongkanban',
      menu: [
        {
          name: '集群概览',
          icon_class: 'icon-jiqun',
          id: '99-1',
          route_name: 'Homepage',
        },
        {
          name: '节点监控',
          id: '99-2',
          icon_class: 'icon-jiedian',
          route_name: 'NodeOverview',
        },
        {
          name: 'GPU监控',
          id: '99-3',
          icon_class: 'icon-GPU',
          route_name: 'GpuOverview',
        },
        {
          name: '项目组监控',
          id: '99-4',
          icon_class: 'icon-zuhujiankong',
          route_name: 'TenantMonitor',
        },
      ],
    },
    {
      name: '系统设置',
      id: '100',
      route_name: 'systemCenter',
      icon_class: 'icon-xitong',
      menu: [
        {
          name: '租户管理',
          id: '100-1',
          icon_class: 'icon-zuhu',
          route_name: 'SpaceManage',
          isPublic: false,
        },
        {
          name: '用户管理',
          id: '100-2',
          icon_class: 'icon-yonghu',
          route_name: 'UserManage',
          isPublic: false,
        },
        {
          name: '角色管理',
          id: '100-3',
          icon_class: 'icon-jiaose',
          route_name: 'RoleManage',
          isPublic: false,
        },
        {
          name: '配额规格管理',
          id: '100-4',
          icon_class: 'icon-guigepeizhi',
          route_name: 'ResourceManagement',
          isPublic: false,
        },
        {
          name: 'License信息',        // 你菜单要显示的名字
          id: '100-5',
          icon_class: 'icon-moxingkaifa', // 可自定义图标
          route_name: 'LicenseInfo',  // 必须和 router.js 的 name 保持一致
          isPublic: true,
        },
      ],
    },
    {
      name: '系统管理',
      id: '101',
      route_name: 'systemManage',
      icon_class: 'icon-xitongguanli',
      menu: [
        {
          name: '可视化组件管理',
          id: '101-1',
          icon_class: 'icon-zujianguanli',
          route_name: 'ComponentManage',
          isPublic: false,
        }, {
          name: '算法模板管理',
          id: '101-2',
          icon_class: 'icon-suanfamoban',
          route_name: 'TemplateManage',
          isPublic: false,
        }
      ],
    },
  ],
};
