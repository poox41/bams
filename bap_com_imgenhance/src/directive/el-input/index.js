/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-04-13 09:22:43
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-04-13 09:29:25
 */
import onlyNumber from './onlyNumber'
const install = (Vue) => {
  Vue.directive('onlyNumber', onlyNumber)
}

if (window.Vue) {
  window['onlyNumber'] = onlyNumber
  Vue.use(install); // eslint-disable-line
}

onlyNumber.install = install
export default onlyNumber
