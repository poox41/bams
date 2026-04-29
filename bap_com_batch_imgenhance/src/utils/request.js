/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2021-01-15 15:54:00
 * @LastEditors: lym
 * @LastEditTime: 2024-07-02 16:45:17
 */
import axios from 'axios'
import { Message } from 'dao-ui-p'
import NProgress from 'nprogress' // progress bar
import { _localStorage } from '@/plugins/storage'
import router from '@/router/index'
import store from '@/store'

// 重试上限次数
axios.defaults.retry = 4
axios.defaults.retryDelay = 1000
// create an axios instance

function responseCode(data, code, message, config) {
  if (code === 400) {
    if (data.code === 'E_TRACE-JAEGER_EXCEEDING_LIMITS_ERROR') {
      Message({
        message: '链路数据量过大，请缩小链路筛选范围' || 'Error',
        type: 'warning',
        duration: 5 * 1000
      })
    } else {
      Message({
        message: message || 'Error',
        type: 'error',
        duration: 5 * 1000
      })
    }
  } else {
    Message({
      message: message || 'Error',
      type: 'error',
      duration: 5 * 1000
    })
  }

  return Promise.reject(new Error(message || 'Error'))
}

const service = axios.create({
  baseURL: process.env.VUE_APP_BASE_API,
  // baseURL: window.__POWERED_BY_QIANKUN__ ? window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__ : process.env.VUE_APP_BASE_API,
  timeout: 20000 // request timeout
})

// request interceptor
service.interceptors.request.use(
  (config) => {
    if (_localStorage.auth_token) {
      config.headers['Authorization'] = 'Bearer ' + _localStorage.auth_token
    }
    // config.headers['Authorization'] = 'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoiODQwNzEyNmUtZDgyMy00N2Q4LWI2ODEtYTI2MDU2M2E0MDE0IiwiZXhwaXJlZF9hdCI6MTY0MTQxMDY1Mn0.H90evZBPlTly7c-JtL2IMNDsgPuzMgJKA6aSlYLwRWM'
    return config
  },
  error => Promise.reject(error)
)

// response interceptor
service.interceptors.response.use(
  (response) => {
    // debugger
    // mock处理
    const data = response || response.data || response.data.data
    const code = response.status
    const message = response.message || ''
    if (code !== 200 && code > 400 && code !== 402) {
      responseCode(data, code, message)
      // return Promise.reject(new Error(message || 'Error'))
    } else if (code === 402) {
      //  license failure ，return path
      return router.push('/license-empower/index')
    } else {
      return data
    }
  },
  (error) => {
    const config = error.config
    const code = error.response.status ? error.response.status : error.response
    const data = error.response.data || error.response
    const message = error.response.data.msg || error.response.data || ''
    if (typeof error.response !== 'undefined') {
      if (error.response.status === 401) {
        // responseCode(message)

        if (window.__POWERED_BY_QIANKUN__ && window.wex && !window.wex.state.tokenEvent) {
          const { setTokenEvent } = window.wex.mapMutations
          setTokenEvent(true)
        } else {
          setTimeout(function() {
            store.dispatch('user/logout').then(() => {
              // location.reload()
              // 带值跳转逻辑，兼容其他系统跳入
              if (location.search) {
                // 如果未登录，带参数跳转跳转登录页 keep=1沿用此前系统登出的逻辑，现增加失效时keep=1
                location.href = `${location.origin}/login${location.search}&route=${location.pathname}&keep=1`
              } else {
                // 失效后重新登录回到失效前页面
                location.href = `${location.origin}/login?route=${location.pathname}&keep=1`
              }
            })
          }, 3000)
        }
      }
    }
    if (message === store.getters.tipsText) {
      return Promise.reject(message)
    }
    responseCode(data, code, message, config)
    NProgress.done()
    return Promise.reject(message)
  }
)

export default service
