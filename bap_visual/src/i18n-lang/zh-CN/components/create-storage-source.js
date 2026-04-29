export default {
  title: '创建存储源',
  nameError: '名称须以字母或数字开头结尾，且名称中不能包含 “.” 或 “-” 以外的特殊字符',
  nameDuplicateError: '名称重复',
  pathDuplicateError: '该服务器地址的路径已被使用，请确认后重新填写！',
  noty: {
    success: '创建存储源 “{name}” 成功',
    error: '创建存储源 “{name}” 失败，错误信息：{message}',
    errorWithoutName: '创建存储源失败，错误信息：{message}'
  },
  nfsvers: 'NFS Version 选项',
  nfsversHelper: '可在 NFS 服务器中通过 "nfsstat –s" 命令查询 NFS Version 值，查询版本值为 3 时，填入值可为 3 或 4；查询版本值为 4 时，可不填或填入 4。',
  accessType: {
    label: '接入类型',
    tooltip: '存储源接入存储资源的类型',
    types: {
      custom: '自定义',
      nfs: 'NFS',
      smb: 'SMB'
    },
    nfs: {
      serverAddress: '服务器地址',
      path: '路径'
    },
    smb: {
      smbServerAddress: '服务器地址',
      dirName: '共享文件夹名称',
      secret: '加密配置',
      secretEmpty: '无可用加密配置',
      secretPlaceholder: '请选择 {namespace} 下，符合类型的加密配置文件'
    },
    custom: {
      accessTypeName: '接入类型名称',
      parameter: '参数'
    }
  },
  sourceName: {
    label: '源名称',
    tooltip: '当前集群中该存储源的唯一源名称'
  },
  readWriteOnce: {
    label: '节点独享',
    tooltip: '当前存储源启用节点独享的访问权限',
    enable: '启用节点独享',
    disable: '禁用节点独享'
  },
  capacity: {
    label: '预分配容量',
    tooltip: '计划分配给存储源的容量大小',
    error: '预分配容量不能为 0',
    helperText: '预分配容量不能大于存储服务器分配给对应目录的容量'
  },
  label: {
    label: '标签',
    tooltip: '针对存储源设置标签，用于查询和匹配'
  },
  reclaimPolicy: {
    label: '回收策略',
    tooltip: '存储卷删除时，存储源中数据是否保留'
  }
}
