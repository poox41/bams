/*
 * @Author: zj.wang
 * @Date: 2019-09-26 10:01:57
 * @LastEditors: zj.wang
 * @LastEditTime: 2019-11-15 10:07:09
 * @Description: 检查模块是否含有权限
 */
export default {
  install: function(Vue, options) {
    Vue.prototype.checkModulePermission = function(moduleName, projectPermission, value) {
      // console.log(moduleName, projectPermission[moduleName], value)
      return cmp(moduleName, projectPermission, value)
    }
  }
}

export function cmp(moduleName, projectPermission, value) {
  // owner拥有所有权限
  if (projectPermission === undefined) {
    return true
  }
  // woner拥有所有权限
  // if (projectPermission && projectPermission.id === 'owner' && projectPermission.name === 'owner') {
  //   return true
  // }
  // dashboard
  if (moduleName.toLowerCase() === 'dashboard') {
    return true
  }
  // owner用于基础设置权限
  if (projectPermission.name === 'owner' && moduleName.toLowerCase() === 'basesetting') {
    return true
  }
  if (projectPermission[moduleName]) {
    // 模块权限
    const permission = projectPermission[moduleName]
    // 是否含有指定权限
    const hasPermission = permission.some(p => permission.includes(value))
    return hasPermission
  } else {
    return false
  }
}
