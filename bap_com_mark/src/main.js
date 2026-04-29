/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-08-19 16:19:01
 * @LastEditors: lym
 * @LastEditTime: 2024-08-22 17:00:56
 */
import Vue from 'vue'
import 'normalize.css/normalize.css' // a modern alternative to CSS resets

import './public-path'
import '@/styles/index.scss' // global css
import '@/styles/style.scss' // 单独引入
import '@/assets/font/iconfont.css' // 自定义图标
import App from './App'
import store from './store'
import router from './router'
import Plugins from '@/plugins'
import '@/assets/svg-icons/index' // icon
// import './permission' // permission control
import './utils/error-log' // error log

import * as filters from './filters' // global filters

import formConfig from '@/config/config'
import unregister from './permission'
import checkModulePermission from './utils/check-module-permission'
import echarts from 'echarts'
import onlyNumber from '@/directive/el-input'
import Directives from '@/directive/permission/index'
import { _typeof } from './utils'
import '@/assets/font/iconfont.css' // iconfont
import VueI18n from 'vue-i18n'
import i18nEN from '@/i18n-lang/en'
import i18nCN from '@/i18n-lang/zh-CN'
const language = localStorage.getItem('language')

/**
 * If you don't want to use mock-server
 * you want to use MockJs for mock api
 * you can execute: mockXHR()
 *
 * Currently MockJs will be used in the production environment,
 * please remove it before going online! ! !
 */
import { mockXHR } from '../mock'
if (process.env.NODE_ENV === 'production') {
  mockXHR()
}
// new Vue({
//   router: router,
//   i18n,
//   store,
//   render: h => h(App)
// }).$mount('#app')
// 子应用模式
let instance = null
let routerA = null
let routerEvent = {}

export async function bootstrap() {
  console.log('vue app bootstraped')
}
// if (!window.__POWERED_BY_QIANKUN__) {
//   routerA = router
//   instance = new Vue({
//     router: routerA,
//     i18n,
//     store,
//     render: h => h(App)
//   }).$mount('#app')
// }
export async function mount(props) {
  console.log('props from main framework', props)
  Vue._installedPlugins = []
  Vue.use(onlyNumber)
  Vue.use(formConfig)
  Vue.use(Plugins)
  Vue.use(VueI18n)
  Vue.use(Directives)

  // 支持的语言类型常量
  const LANG = {
    EN: 'en-US',
    ZH: 'zh-CN'
  }
  const i18n = new VueI18n({
    locale: language || LANG.ZH,
    messages: {
      [LANG.EN]: i18nEN,
      [LANG.ZH]: i18nCN
    }
  })
  props.onGlobalStateChange((state, prev) => {
    // state: 变更后的状态; prev 变更前的状态
    console.log(state, prev, 'state')
    i18n.locale = state.language
  })
  // 全局类型判断
  Vue.prototype._typeof = _typeof
  Vue.prototype.qiankun = window.__POWERED_BY_QIANKUN__
  // register global utility filters
  Object.keys(filters).forEach((key) => {
    Vue.filter(key, filters[key])
  })
  Vue.config.productionTip = false
  console.log('Vue.process', process)

  Vue.prototype.$echarts = echarts

  Vue.use(checkModulePermission)
  Vue.prototype.instance = instance
  // console.log(store)
  if (window.__POWERED_BY_QIANKUN__) {
    routerA = router(props.name)
  } else {
    routerA = router()
  }
  routerEvent = unregister(routerA)
  instance = new Vue({
    router: routerA,
    i18n,
    store,
    render: h => h(App)
  }).$mount('#app')
  // setTimeout(() => {

  // }, 10)
}

export async function unmount() {
  instance.$destroy()
  if (window.wex) {
    window.wex.off('clusterValue')
    window.wex.off('clusters')
    window.wex.off('lang')
    window.wex.off('mfAuth')
  }
  instance.$el.innerHTML = ''
  routerEvent()
  instance = null
  routerA = null
}
