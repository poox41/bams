/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-08-19 16:19:01
 * @LastEditors: lym
 * @LastEditTime: 2024-06-05 15:53:00
 */
import Vue from 'vue'
import 'normalize.css/normalize.css' // a modern alternative to CSS resets
import 'swagger-ui/dist/swagger-ui.css'
import 'jsoneditor-m/dist/jsoneditor.min.css'
import config from '@/config'
import './public-path'
import '@/styles/style.css' // 单独引入
import '@/assets/icon/iconfont.css' // 自定义图标
import '@/assets/icon/iconfont.js'
import App from './App'
import store from './store'
import router from './router'
import Plugins from '@/plugins'
import '@/assets/svg-icons/index' // icon
import _ from 'lodash'
// TODO:引入wex
import '@/store/wex'
import {
  registerMicroApps,
  runAfterFirstMounted,
  setDefaultMountApp,
  start
} from 'qiankun'
import fetch from 'isomorphic-fetch'
import { getMenuList, getComponentAdress } from './api/user' // eslint-disable-line
import VueI18n from 'vue-i18n'
import i18nEN from '@/i18n-lang/en'
import i18nCN from '@/i18n-lang/zh-CN'
const language = localStorage.getItem('language')

const { homeName } = config

Vue.prototype.$config = config
Vue.use(Plugins)
Vue.use(VueI18n)

Vue.prototype._ = _
// register global utility filters

Vue.config.productionTip = false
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

let app = null
function render({ appContent, loading }) {
  if (!app) {
    app = new Vue({
      el: '#container',
      router,
      store,
      i18n,
      data() {
        return {
          content: appContent,
          loading
        }
      },
      render(h) {
        return h(App, {
          props: {
            content: this.content,
            loading: this.loading
          }
        })
      }
    })
  } else {
    app.content = appContent
    app.loading = loading
  }
}

function genActiveRule(routerPrefix) {
  return location => location.pathname.startsWith(routerPrefix)
}

render({ loading: true })

// 支持自定义获取请参阅: https://github.com/kuitos/import-html-entry/blob/91d542e936a74408c6c8cd1c9eebc5a9f83a8dc0/src/index.js#L163
const request = url =>
  fetch(url, {
    referrerPolicy: 'origin-when-cross-origin'
  })
// TODO:异步注册子应用,getComponentAdress,getMenuList
getMenuList().then((res) => {
  // 组件去除相同host
  const resData = _.uniqBy(res, 'service_host')
  const platForm = window.localStorage.getItem('PLATFORM')
  const _res = []

  if (platForm === 't_visual') {
    // const host = resData.find(item => item.service_name === 't_visual') || {}
    _res.push({
      name: 'microservice/complat/visual',
      entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/visualRes' : '//localhost:8800/microservice/complat/flow',
      // entry: process.env.NODE_ENV === 'production' ? `${window.location.protocol}//${host.service_host}` : '//localhost:8800',
      render,
      activeRule: genActiveRule(`/microservice/complat/visual`)
    })
    // return
  } else {
    // 目前以下组件注册为同一个项目，后期t_video_draw_frame会抽出为单独项目
    const markArr = [
      't_img_detect',
      't_text_detect',
      't_img_classification',
      // 't_video_draw_frame',
      't_text_classification'
    ]
    resData.forEach((i) => {
      // 图像增强
      if (i.service_name === 't_img_enhancement') {
        i.name = 'microservice/complat/enhance'
        // i.entry = process.env.NODE_ENV === 'production' ? `${window.location.protocol}//${i.service_host}` : '//localhost:8699'
      } else if (markArr.includes(i.service_name)) {
        i.name = 'microservice/complat/mark'
        // i.entry = process.env.NODE_ENV === 'production' ? `${window.location.protocol}//${i.service_host}` : '//localhost:8799'
      } else if (i.service_name === 't_batch_img_enhancement') {
        i.name = 'microservice/complat/batchenhance'
        // i.entry = process.env.NODE_ENV === 'production' ? `${window.location.protocol}//${i.service_host}` : '//localhost:8899'
      } else if (i.service_name === 't_video_draw_frame') {
        i.name = 'microservice/complat/videoframe'
        // i.entry = process.env.NODE_ENV === 'production' ? `${window.location.protocol}//${i.service_host}` : '//localhost:9199'
      }

      if (i.name) {
        _res.push({
          name: i.name,
          entry: i.entry,
          render,
          activeRule: genActiveRule(`/${i.name}`)
        })
      }
    })
  }
  console.log(_res, 99)
  // 注册子应用
  registerMicroApps(_res,
    {
      beforeLoad: [
        (app) => {
          console.log('before load', app)
        }
      ],
      beforeMount: [
        (app) => {
          console.log('before mount', app)
        }
      ],
      afterMount: [
        (app) => {
          console.log('after mount', app)
        }
      ],
      afterUnmount: [
        (app) => {
          console.log('after unload', app)
          app.render({ appContent: '', loading: false })
        }
      ]
    },
    {
      fetch: request
    },
  )

  /**
 * @description 设置哪个子应用程序在主加载后默认处于活动状态
 * @param defaultAppLink: string 跳转链接
 */
  setDefaultMountApp('/microservice/complat/' + homeName)

  /**
 * @description 第一个应用构建完成后执行
 * @param 要执行的函数
 */
  runAfterFirstMounted(() => console.info('first app mounted'))

  /**
 * @description 启动主应用
 * @param prefetch 是否在第一次安装子应用程序后预取子应用程序的资产,默认为 true
 * @param jsSandbox 是否启用沙盒，当沙盒启用时，我们可以保证子应用程序是相互隔离的,默认为 true
 * @param singular 是否在一个运行时只显示一个子应用程序，这意味着子应用程序将等待挂载，直到卸载之前,默认为 true
 * @param fetch 设置一个fetch function,默认为 window.fetch
 */
  // TODO: 这里是启动函数，如果不想在注册后立即启动可以放在你需要的地方
  start({
    prefetch: true,
    jsSandbox: true,
    singular: true
  })
})

