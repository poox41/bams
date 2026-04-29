/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-03 11:43:35
 * @LastEditors: mayako
 * @LastEditTime: 2020-04-01 16:44:58
 */
import Element from 'dao-ui'
import '@/styles/element-variables.scss'
import Cookies from 'js-cookie'

export default function install(Vue) {
  Vue.use(Element, {
    size: Cookies.get('size') || 'medium' // set element-ui default size
  })
  // setDefault(Vue)
}
