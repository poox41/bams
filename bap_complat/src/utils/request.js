/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-08-21 17:51:46
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-11 16:06:43
 */
import axios from 'axios'
import { MessageBox, Message } from 'dao-ui'
import store from '@/store'
import { getToken, removeToken } from '@/utils/index'
import NProgress from 'nprogress' // progress bar
import _ from 'lodash'
import { i18n } from '../plugins/vue-i18n'
// import router from '@/router'

// 重试上限次数
axios.defaults.retry = 4
axios.defaults.retryDelay = 1000
const pending = []
const CancelToken = axios.CancelToken

// create an axios instance
const service = axios.create({
  baseURL: process.env.VUE_APP_BASE_API, // url = base url + request url
  // withCredentials: true, // send cookies when cross-domain requests
  timeout: 20000 // request timeout
})
// request interceptor
service.interceptors.request.use(
  (config) => {
    // const { token } = JSON.parse(window.localStorage.getItem('USER'))
    // if (token) {
    //   config.headers['Authorization'] = 'Bearer ' + token
    // }
    // config.headers['Authorization'] = 'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoiODQwNzEyNmUtZDgyMy00N2Q4LWI2ODEtYTI2MDU2M2E0MDE0IiwiZXhwaXJlZF9hdCI6MTY0MTQxMDY1Mn0.H90evZBPlTly7c-JtL2IMNDsgPuzMgJKA6aSlYLwRWM'
    // do something before request is sent
    const extraApi = [
      '/v1/settings/theme',
      '/v1/micro?service_type=child',
      '/v1/openlogin'
    ]
    if (!extraApi.includes(config.url) && (getToken() || store.getters.token)) {
    // if (getToken() || store.getters.token) {
      // config.headers['Authorization'] = 'Bearer ' + getToken()
      config.headers['Authorization'] = 'Bearer ' + getToken()
      // 配置请求
      config.cancelToken = new CancelToken((c) => {
        pending.push({
          'u': config.url,
          'f': c
        })
      })
      // let each request carry token
      // ['X-Token'] is a custom headers key
      // please modify it according to the actual situation
      // 用户登录 token
      // config.headers['Authorization'] = getToken()
    }
    return config
  },
  error => Promise.reject(error)
)

// response interceptor
service.interceptors.response.use(

  /**
   * If you want to get http information such as headers or status
   * Please return  response => response
  */

  /**
   * Determine the request status by custom code
   * Here is just an example
   * You can also judge the status by HTTP Status Code
   */
  (response) => {
    const data = response.data.data || response.data
    const code = response.status
    const message = response.message || ''
    const headers = response.headers

    // removePending(response.config)
    // if the custom code is not 20000, it is judged as an error.
    if (code !== 20000 && code > 201) {
      // Message({
      //   message: message || 'Error',
      //   type: 'error',
      //   duration: 5 * 1000
      // })
      responseCode(data, code, message)
      return Promise.reject(new Error(message || 'Error'))
    } else if (response.headers['content-type'] === 'application/octet-stream') {
      // 文件流处理 下载文件
      // console.log('下载文件', response)
      const content = headers['content-disposition']
      // var file_name = 'a' + '.zip'
      // var index = content.indexOf('=')
      // if (index > 0) {
      //   file_name = content.substr(index + 1)
      //   file_name = decodeURIComponent(file_name)
      // }

      // filename为后台返回，统一为"attachment;fileName=config.zip"
      // console.log('文件名截取：', (_.split(content, 'fileName=')))
      let file_name = (_.split(content, 'fileName='))[1] // 获取文件名称
      // console.log('下载文件：file_name：', file_name)
      file_name = decodeURIComponent(file_name) // 解码

      if ('download' in document.createElement('a')) { // 非IE下载
        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', file_name)
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
      } else { // IE 10+ 下载
        navigator.msSaveBlob(new Blob([response.data]), file_name)
      }
    } else {
      return data
    }
  },
  (error) => {
    // console.log('response error' + error) // for debug
    NProgress.done()
    const config = error.config
    if (error.code === 'ECONNABORTED') {
      return axios(config)
    }
    const code = error.response.status
    const data = error.response.data.data || error.response.data
    const message = error.response.data.message || ''
    responseCode(data, code, message, config)
    return Promise.reject(message)
  }
)

export default service

function responseCode(data, code, message, config) {
  // 登录失效
  if (code === 401) {
    removeToken()
    NProgress.start()
    if (data && data.loginURL) {
      window.location.href = data.loginURL
    } else {
      // window.location.href = '/dsm-login'
      Message({
        message: '无权限',
        type: 'error',
        duration: 5 * 1000
      })
    }
    NProgress.done()
    // })
  } else if (code === 409) {
    // 重复
    // Message({
    //   message: message || 'Error',
    //   type: 'error',
    //   duration: 5 * 1000
    // })
  } else if (code === 403) {
    // 删除pending请求
    removePending(config)
    // 拒绝访问
    if (config.url === '/api/mc/v1/clusters') {
      return '403'
      // Message({
      //   message: '警告哦，这是一条警告消息',
      //   type: 'warning'
      // })
    } else {
      MessageBox.confirm(i18n.t('forbidden'), {
        confirmButtonText: i18n.t('common.confirm'),
        cancelButtonText: i18n.t('common.cancel'),
        type: 'warning',
        center: true
      }).then(() => {
        // store.dispatch('user/resetToken').then(() => {
        //   location.reload()
        // })
        // 路由跳转
        // router.replace({ name: 'Dashboard' })
      })
    }
  } else if (code > 499) {
    // 请求配置中显示错误提示
    if (config.showMessage) {
      Message({
        message: message || 'Error',
        type: 'error',
        duration: 5 * 1000
      })
    }
  } else {
    // console.log('???----', 500)
    Message({
      message: message || 'Error',
      type: 'error',
      duration: 5 * 1000
    })
  }
  return Promise.reject(new Error(message || 'Error'))
}

// 删除pending请求
function removePending(config) {
  pending.forEach((item, index) => {
    if (!config) {
      if (item.u === config.url) {
        item.f() // 取消请求
        pending.splice(index, 1) // 移除当前请求记录
      }
    } else {
      item.f() // 取消请求
      pending.splice(index, 1) // 移除当前请求记录
    }
  })
}

