/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-03 11:43:35
 * @LastEditors: mayako
 * @LastEditTime: 2020-03-24 14:09:51
 */
// 请将所有需要全局注册的插件以及补丁都放在这里统一注册，或者倒入，这些将会在 app 启动前运行
import storage from '@/plugins/storage'
// import sentry from '@/plugins/sentry'
import VueLodash from '@/plugins/lodash'
import { i18n } from '@/plugins/vue-i18n'
import Vuemoment from '@/plugins/moment'
import DaoUI from '@/plugins/dao-ui'
import VueMonitor from '@/plugins/monitor'
import { lang } from '@/api/user'

lang().then((res) => {
  i18n.mergeLocaleMessage('en-US', res.en)
  i18n.mergeLocaleMessage('zh-CN', res.zh)
})

export default function install(Vue) {
  Vue.use(VueMonitor)
  Vue.use(storage)
  // Vue.use(sentry)
  Vue.use(VueLodash)
  Vue.use(Vuemoment)
  Vue.use(DaoUI)
}

// 把需要给 main.js 用于根组件 options 的暴露放在这里
export { i18n }
