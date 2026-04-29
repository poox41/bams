/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-03 11:43:35
 * @LastEditors: lym
 * @LastEditTime: 2024-06-05 17:37:16
 */
// 请将所有需要全局注册的插件以及补丁都放在这里统一注册，或者倒入，这些将会在 app 启动前运行
import storage from '@/plugins/storage'
// import { i18n } from '@/plugins/vue-i18n'
import Vuemoment from '@/plugins/moment'
import Vuelodash from '@/plugins/lodash'
import DaoUI from '@/plugins/dao-ui'
import VueMonitor from '@/plugins/monitor'
// import request from '@/utils/request'
// request({
//   url: 'http://localhost:9527/lang',
//   method: 'get'
// }).then((res) => {
//   i18n.mergeLocaleMessage('en-US', res.en)
//   i18n.mergeLocaleMessage('zh-CN', res.zh)
// })
export default function install(Vue) {
  Vue.use(VueMonitor)
  Vue.use(storage)
  Vue.use(Vuemoment)
  Vue.use(DaoUI)
  Vue.use(Vuelodash)
}

// 把需要给 main.js 用于根组件 options 的暴露放在这里
// export { i18n }
