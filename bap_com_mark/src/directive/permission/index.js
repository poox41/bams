/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2020-03-10 14:26:45
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-02-17 15:42:19
 */
import permission from './permission'

const directives = {
  permission
}

export default {
  install(Vue) {
    Object.keys(directives).forEach((key) => {
      Vue.directive(key, directives[key])
    })
  }
}
