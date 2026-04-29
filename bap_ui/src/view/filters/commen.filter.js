/*
 * @Description: 过滤器
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-24 14:48:51
 * @LastEditors: Tentel
 * @LastEditTime: 2022-11-09 14:40:27
 */
// 图片标注-数据类型
export function dataTypeFilter(value) {
  const dataType = {
    image: "图片",
    text: "文本",
    video: "视频",
    audio: "音频"
  };
  return value ? dataType[value] : '-';
}
// 图片标注-标注类型
export function annotationTypeFilter(value) {
  const type = {
    img_detect: "图片检测",
    img_classification: "图片分类",
    text_classification: "文本分类",
    text_detect: "文本检测"
  };
  return type[value] || '-';
}
// 标注格式
export function labelFormatFilter(value) {
  const type = {
    'YOLOv5 txt': 'YOLOv5 txt格式',
    'COCO json': 'COCO json格式',
    'VOC xml': 'VOC xml格式',
    'VOC2017 txt': 'VOC2017 txt格式',
    ImageFolder: 'ImageFolder格式',
    'VOC2017 txt': 'VOC2017 txt格式',
    other: '其他'
  };
  return type[value] || '-';
}
// 默认文件logo
export function fileIcon(value) {
  const type = {
    txt: 'icon-File-TXT',
    csv: 'icon-File-CSV',
    mp4: 'icon-File-mp4',
  };
  return type[value] || 'icon-File';
}
// 模型压缩-压缩版本列表-压缩来源
export function comparessSourceFilter(value) {
  const type = {
    model_version: "原始模型",
    compress_version: "选择压缩版本",
  };
  return type[value] || '-';
}
// 模型压缩-压缩版本列表-压缩状态
export function comparessStatusFilter(value) {
  const type = {
    ready: "等待运行",
    creating: "压缩任务创建中",
    pending: "运行挂起：压缩任务创建中",
    running: "压缩任务运行中",
    stopping: "压缩任务终止中",
    completed: "压缩任务执行完成",
    success: "压缩任务执行成功",
    failed: "训练失败",
    insufficient: "资源不足，排队中",
    unkonw: "状态未知",
  };
  return type[value] || '-';
}
// 秒转时分秒
export function secondsFilter(value) {
  const result = parseInt(value); // eslint-disable-line
  const h = Math.floor(result / 3600) < 10 ? `0${Math.floor(result / 3600)}` : Math.floor(result / 3600); // eslint-disable-line
  const m = Math.floor((result / 60 % 60)) < 10 ? `0${Math.floor((result / 60 % 60))}` : Math.floor((result / 60 % 60)); // eslint-disable-line
  const s = Math.floor((result % 60)) < 10 ? `0${Math.floor((result % 60))}` : Math.floor((result % 60)); // eslint-disable-line

  let res = '';
  if (h !== '00') res += `${h}h`;
  if (m !== '00') res += `${m}min`;
  res += `${s}s`;
  return res;
}
// 百分号2位
export function toFixedTwo(value) {
  let res = '';
  if (value === '' || value == null) {
    res = '-';
  } else {
    res = `${(value * 100).toFixed(2)}%`;
  }
  return res;
}
// 协作者数组转字符串
export function workersFilter(workers) {
  let str = '-';
  if (workers) {
    const workersTemp = workers.map(item => item.username);
    str = workersTemp.join(',');
  }

  return str;
}
// 模型仓库-模型来源
export function modelSourceFilter(value) {
  const type = {
    local: "本地上传",
    training: "训练任务导入",
    compress: "压缩任务"
  };
  return type[value] || '-';
}
// 模型训练-训练状态
export function trainStatusFilter(value) {
  const type = {
    READY: "等待创建",
    WAITING: '任务排队中',
    PENDING: '运行异常',
    CREATING: '任务创建中',
    RUNNING: '任务运行中',
    STOP: '任务终止',
    CANCEL: '排队取消',
    SUCCESS: '任务完成',
    FAILED: '任务失败',
    DELETED: '任务已删除'
  };
  return type[value] || '-';
}

export function projectTypeFilter(value) {
  const type = {
    task: "任务式开发",
    notebook: 'NoteBook',
    visualization: '可视化开发'
  };
  return type[value] || '-';
}

// 租户监控-任务类型
export function taskTypeFilter(value) {
  const type = {
    train: "训练任务",
    workbench: '算法工作台',
    compress: '压缩任务',
    service: '模型服务',
    imgEnhancement: '批量图像增强',
    predictServer: '模型推理',
    image: '模型镜像',
    compress_workbench: '模型压缩工作台',
  };
  return type[value] || '-';
}

// 模型压缩-压缩模式
export function compressType(value) {
  const type = {
    Edit: "编辑模式",
    Interaction: '交互模式'
  };
  return type[value] || '-';
}

// 模型压缩-模型文件格式
export function modelFileTypeFilter(value) {
  const type = {
    origin: "pytorch格式",
    torchscript: 'torchscript格式',
    savedmodel: 'savedmodel格式'
  };
  return type[value] || '-';
}
// 模型压缩-压缩来源
export function compressSource(value) {
  const type = {
    model_version: "仓库导入",
    compress_version: '压缩版本'
  };
  return type[value] || '-';
}
// 模型压缩-压缩策略
export function compressionStrategy(value) {
  const type = {
    pruning: "剪枝",
    quantization: '量化',
    distilling: '蒸馏',
    custom: '自定义'
  };
  if (value.strategy === 'pruning') {
    const pruningType = {
      Prune: '剪枝',
      FineTuning: '微调',
      Sparse: '稀疏化操作'
    };
    if (value.compress_parameter.mode) {
      return `剪枝-${pruningType[value.compress_parameter.mode]}` || '-';
    }
    return '-';
  }
    return type[value.strategy] || '-';
}
// 模型压缩含业务的百分号2位
export function toBusinessFixedTwo(item, type) {
  let res = '';
  // 剪枝没有精确度准确度
  if (['model_precision', 'model_accuracy'].includes(type)) {
    if (item.strategy === 'pruning' && item.compress_parameter.mode === 'Prune') {
      return '-';
    }
  }
  // 蒸馏、稀疏化和剪枝没有压缩比
  if (['model_compression'].includes(type)) {
    if (item.strategy === 'distilling' || (item.strategy === 'pruning' && (item.compress_parameter.mode === 'Prune' || item.compress_parameter.mode === 'Sparse'))) {
      return '-';
    }
    if (item[type] && (1 - Number(item[type])) < 0.0001) {
      return `< 0.01%`;
    }
    if (item[type] === '' || item[type] == null) {
      return '-';
    }
    // 压缩效果需要 1-返回值
    return `${((1 - Number(item[type])) * 100).toFixed(2)}%`;
  }
  if (item[type] === '' || item[type] == null) {
    res = '-';
  } else {
    res = `${(item[type] * 100).toFixed(2)}%`;
  }
  return res;
}
