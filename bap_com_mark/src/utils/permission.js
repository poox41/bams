/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-09-03 15:45:47
 * @LastEditors: zj.wang
 * @LastEditTime: 2019-09-26 10:22:11
 */
import store from '@/store'

/**
 * @param {Array} value
 * @returns {Boolean}
 * @example see @/views/permission/directive.vue
 */
export default function checkPermission(value) {
  if (value && value instanceof Array && value.length > 0) {
    const roles = store.getters && store.getters.roles
    const permissionRoles = value

    const hasPermission = roles.some(role => permissionRoles.includes(role))

    if (!hasPermission) {
      return false
    }
    return true
  } else {
    console.error(`need roles! Like v-permission="['admin','editor']"`)
    return false
  }
}
