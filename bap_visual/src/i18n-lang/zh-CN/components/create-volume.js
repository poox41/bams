export default {
  title: '创建存储卷',
  appTitle: '应用 “{name}” 添加存储卷',
  nameError: '名称须以字母或数字开头结尾，且名称中不能包含 “.” 或 “-” 以外的特殊字符',
  nameDuplicateError: '名称重复',
  noty: {
    success: '创建存储卷 “{name}” 成功',
    error: '创建存储卷 “{name}” 失败，错误信息：{message}',
    errorWithoutName: '创建存储失败，错误信息：{message}'
  },
  storageAccess: {
    label: '存储接入',
    tooltip: '存储类型是由平台管理员设置，用于定义用户可以选择的存储类型',
    selector: '选择器',
    aStorageSource: '一个存储源',
    sourceMatchLabel: '指定标签下的存储源',
    addSourceMatchLabel: '请添加指定标签',
    selectStorageSource: '请选择存储源',
    storageSourceHelpText: '请联系平台管理员确认是否有可用存储源！',
    selectStorageClass: '请选择存储类型',
    storageClassHelpText: '请具有存储权限的人员在基础设施的存储中创建',
    search: '搜索存储类型'
  },
  volumeName: {
    label: '卷名称',
    tooltip: '当前租户中该存储卷的唯一卷名称'
  },
  readWriteOnce: {
    label: '节点独享',
    tooltip: '当前存储卷启用节点独享的访问权限',
    enable: '启用节点独享',
    disable: '禁用节点独享'
  },
  capacity: {
    label: '容量',
    tooltip: '当前存储卷的大小'
  },
  label: {
    label: '标签',
    tooltip: '针对存储卷设置标签，用于查询'
  }
}
