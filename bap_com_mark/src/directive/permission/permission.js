/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-09-03 15:45:47
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-02-17 16:08:34
 */
// import store from '@/store'

export default {
  inserted(el, binding, vnode) {
    const { value } = binding
    if (value) {
      el.style.display = 'none'
    }
    // const roles = store.getters && store.getters.roles

    // if (value && value instanceof Array && value.length > 0) {
    //   const permissionRoles = value

    //   const hasPermission = roles.some(role => permissionRoles.includes(role))

    //   if (!hasPermission) {
    //     el.parentNode && el.parentNode.removeChild(el)
    //   }
    // } else {
    //   throw new Error(`need roles! Like v-permission="['admin','editor']"`)
    // }
  }
}
