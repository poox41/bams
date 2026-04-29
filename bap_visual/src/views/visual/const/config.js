// 如果你不知道自己在做什么，请勿更改本配置内容

// 算法组件表单对象
export const initformData = [
  {
    name: '数据导入', // 组件名称
    soruce: 'origin', // 组件来源 origin 平台内置，new 管理员新增
    component_type: 'train', // 组件类型
    component_direction: 'img_classification', // 处理方向
    no: 'train_1', // 组件编号
    description: '计算机视觉图像分类训练组件，输入epochs确定训练轮数', // 描述
    is_only_one: true, // 是否画布上只允许一个
    run_params: {// 运行参数， 没有default值代表该参数必填
      name: 'epochs', // 参数名称
      type: 'string', // 类型
      default: 50, // 默认值
      help: '训练轮数', // 参数说明
      required: true

    },
    input_params: [ // 输入参数， 对应组件上面有n个可连接点 可能为空

    ],
    output_params: [ // 输出参数，对应组件下面n个可连接点 可能为空
      {
        name: 'train_dir', // 输入参数名称
        index: 1,
        type: '1', // 输入参数类型
        help: '帮助',
        required: false,
        id: Math.random().toString(36).substr(2)
      }
    ]
  },
  {
    name: '数据分割', // 组件名称
    soruce: 'origin', // 组件来源 origin 平台内置，new 管理员新增
    component_type: 'train', // 组件类型
    component_direction: 'img_classification', // 处理方向
    no: 'train_2', // 组件编号
    description: '计算机视觉图像分类训练组件，输入epochs确定训练轮数', // 描述
    is_only_one: false, // 是否画布上只允许一个
    run_params: {// 运行参数， 没有default值代表该参数必填
      name: 'epochs', // 参数名称
      type: 'string', // 类型
      default: 50, // 默认值
      help: '训练轮数', // 参数说明
      required: true,
      field: 'input' // 输入框类型 input｜select

    },
    input_params: [ // 输入参数， 对应组件上面有n个可连接点 可能为空
      {
        name: 'algorithm', // 输入参数名称
        index: 1,
        type: '1', // 输入参数类型
        help: '帮助',
        required: false, // true|false 判断是否必连
        id: Math.random().toString(36).substr(2)
      }
    ],
    output_params: [ // 输出参数，对应组件下面n个可连接点 可能为空
      {
        name: 'train_dir', // 输入参数名称
        index: 1,
        type: '2', // 输入参数类型
        help: '帮助',
        required: false,
        id: Math.random().toString(36).substr(2)
      },
      {
        name: 'val_dir',
        index: 2,
        type: '2',
        help: '帮助',
        required: false,
        id: Math.random().toString(36).substr(2)
      }
    ]
  },
  {
    name: '数据转换', // 组件名称
    soruce: 'origin', // 组件来源 origin 平台内置，new 管理员新增
    component_type: 'train', // 组件类型
    component_direction: 'img_classification', // 处理方向
    no: 'train_3', // 组件编号
    description: '计算机视觉图像分类训练组件，输入epochs确定训练轮数', // 描述
    is_only_one: false, // 是否画布上只允许一个
    run_params: {// 运行参数， 没有default值代表该参数必填
      name: 'epochs', // 参数名称
      type: 'string', // 类型
      default: 50, // 默认值
      help: '训练轮数', // 参数说明
      required: true

    },
    input_params: [ // 输入参数， 对应组件上面有n个可连接点 可能为空
      {
        name: 'algorithm', // 输入参数名称
        index: 1,
        type: '2', // 输入参数类型
        help: '帮助',
        required: false, // true|false 判断是否必连
        id: Math.random().toString(36).substr(2)
      }
    ],
    output_params: [ // 输出参数，对应组件下面n个可连接点 可能为空
      {
        name: 'train_dir', // 输入参数名称
        index: 1,
        type: '3', // 输入参数类型
        help: '帮助',
        required: false,
        id: Math.random().toString(36).substr(2)
      }
    ]
  },
  {
    name: '验证', // 组件名称
    soruce: 'origin', // 组件来源 origin 平台内置，new 管理员新增
    component_type: 'train', // 组件类型
    component_direction: 'img_classification', // 处理方向
    no: 'train_4', // 组件编号
    description: '计算机视觉图像分类训练组件，输入epochs确定训练轮数', // 描述
    is_only_one: false, // 是否画布上只允许一个
    run_params: {// 运行参数， 没有default值代表该参数必填
      name: 'epochs', // 参数名称
      type: 'string', // 类型
      default: 50, // 默认值
      help: '训练轮数', // 参数说明
      required: true,
      field: 'input' // 输入框类型 input｜select

    },
    input_params: [ // 输入参数， 对应组件上面有n个可连接点 可能为空
      {
        name: 'algorithm', // 输入参数名称
        index: 1,
        type: '3', // 输入参数类型
        help: '帮助',
        required: false, // true|false 判断是否必连
        id: Math.random().toString(36).substr(2)
      },
      {
        name: 'algorithm', // 输入参数名称
        index: 1,
        type: '5', // 输入参数类型
        help: '帮助',
        required: false, // true|false 判断是否必连
        id: Math.random().toString(36).substr(2)
      }
    ],
    output_params: [
    ]
  },
  {
    name: 'VGG16', // 组件名称
    soruce: 'origin', // 组件来源 origin 平台内置，new 管理员新增
    component_type: 'train', // 组件类型
    component_direction: 'img_classification', // 处理方向
    no: 'train_5', // 组件编号
    description: '计算机视觉图像分类训练组件，输入epochs确定训练轮数', // 描述
    is_only_one: false, // 是否画布上只允许一个
    run_params: {// 运行参数， 没有default值代表该参数必填
      name: 'epochs', // 参数名称
      type: 'string', // 类型
      default: 50, // 默认值
      help: '训练轮数', // 参数说明
      required: true,
      field: 'input' // 输入框类型 input｜select

    },
    input_params: [ // 输入参数， 对应组件上面有n个可连接点 可能为空

    ],
    output_params: [ // 输出参数，对应组件下面n个可连接点 可能为空
      {
        name: 'train_dir', // 输入参数名称
        index: 1,
        type: '4', // 输入参数类型
        help: '帮助',
        required: false,
        id: Math.random().toString(36).substr(2)
      }
    ]
  },
  {
    name: '训练', // 组件名称
    soruce: 'origin', // 组件来源 origin 平台内置，new 管理员新增
    component_type: 'train', // 组件类型
    component_direction: 'img_classification', // 处理方向
    no: 'train_6', // 组件编号
    description: '计算机视觉图像分类训练组件，输入epochs确定训练轮数', // 描述
    is_only_one: false, // 是否画布上只允许一个
    run_params: {// 运行参数， 没有default值代表该参数必填
      name: 'epochs', // 参数名称
      type: 'string', // 类型
      default: 50, // 默认值
      help: '训练轮数', // 参数说明
      required: true,
      field: 'input' // 输入框类型 input｜select

    },
    input_params: [ // 输入参数， 对应组件上面有n个可连接点 可能为空
      {
        name: 'algorithm', // 输入参数名称
        index: 1,
        type: '3', // 输入参数类型
        help: '帮助',
        required: false, // true|false 判断是否必连
        id: Math.random().toString(36).substr(2)
      },
      {
        name: 'algorithm', // 输入参数名称
        index: 2,
        type: '4', // 输入参数类型
        help: '帮助',
        required: false, // true|false 判断是否必连
        id: Math.random().toString(36).substr(2)
      }
    ],
    output_params: [ // 输出参数，对应组件下面n个可连接点 可能为空
      {
        name: 'train_dir', // 输入参数名称
        index: 1,
        type: '5', // 输入参数类型
        help: '帮助',
        required: false,
        id: Math.random().toString(36).substr(2)
      }
    ]
  }
]

// 判断节点表单对象
// export const decision = {
//   name: "判断节点",
//   description: "判断节点",
//   triggerType: "", // 触发条件
//   targetUnit: null, // 目标单位
//   statusUnit: null, // 单位状态
//   targetArea: null, // 区域
//   situationTime: null, // 态势时间
//   countdown: null, // 倒计时
//   selectTime: null // 指定时间点
// };

//
// export const stencilList = [
//   { label: '判断节点', value: 'fork' },
//   { label: '算法组件', value: 'pipeline' }
// ]
// dag-edge边的配置数据
export const commonEdage = {
  attrs: {
    line: {
      stroke: 'rgba(137, 142, 148, 1)',
      strokeWidth: 1,
      targetMarker: {
        name: 'classic',
        size: 8
      }
    }
  },
  connector: {
    name: 'curve'
  },
  defaultLabel: {
    markup: [
      {
        tagName: 'rect',
        selector: 'body'
      },
      {
        tagName: 'text',
        selector: 'label'
      }
    ],
    attrs: {
      label: {
        fontSize: 14,
        textAnchor: 'middle',
        textVerticalAnchor: 'middle',
        pointerEvents: 'none',
        fill: '#2CFEFF'
      }
    },
    position: {
      distance: 0.5
    }
  },
  // labels: "是",
  router: {
    name: 'manhattan'
  },
  zIndex: 0
}
// dag-node节点链接桩群组的配置数据
export const commonPortsGroups = {
  in: {
    position: 'top',
    attrs: {
      circle: {
        r: 3,
        magnet: 'passive',
        fill: '#fff',
        fillOpacity: '0',
        stroke: '#898E94',
        strokeOpacity: '1',
        strokeWidth: 1,
        style: {
          visibility: 'visible'
        }
      }
    }
  },
  out: {
    position: 'bottom',
    attrs: {
      circle: {
        r: 3,
        magnet: true,
        fill: '#fff',
        fillOpacity: '0',
        stroke: '#898E94',
        strokeOpacity: '1',
        strokeWidth: 1,
        style: {
          visibility: 'visible'
        }
      }
    }
  }
}
