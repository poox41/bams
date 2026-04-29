/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-03-23 14:13:45
 * @LastEditors: Tentel
 * @LastEditTime: 2022-05-07 10:24:22
 */
import request from '@/utils/request'
import { version } from './config'

// 自定义主题获取
export function getStyleOption() {
  return request({
    url: `${version}/settings/theme`,
    method: 'get'
  })
}
// 获取登录方式
export function getLoginMethods(data) {
  return request({
    url: `${version}/settings/login_type`,
    method: 'get',
    data
  })
}
// 获取token
export function getToken(data) {
  return request({
    url: `${version}/get_token`,
    method: 'post',
    data
  })
}
// 用户绑定
export function bindUser(data) {
  return request({
    url: `${version}/oauth_user_bind`,
    method: 'post',
    data
  })
}
// 登录
export function login(data) {
  return request({
    url: `${version}/login`,
    method: 'post',
    data
  })
}

// 退出keycloak登录
export function logout(data) {
  return request({
    url: `${version}/logout`,
    method: 'post',
    data
  })
}

// 获取用户信息
export function getUserInfo(data) {
  return request({
    url: `${version}/user/info`,
    method: 'get',
    data
  })
}

// 获取所有的租户
export function getALlSpaces(data) {
  return request({
    url: `${version}/organizations/spaces`,
    method: 'get',
    data
  })
}

// 获取子应用
export function getComponentAdress() {
  return request({
    url: `${version}/micro?service_type=system`,
    method: 'get'
  })
}

// 语言
export function lang(data) {
  return new Promise((resolve, reject) => {
    const data = {
      zh: {
        sidebar: {
          apc: '文档功能'
        }
      },
      en: {
        sidebar: {
          apc: 'docApc'
        }
      }
    }
    resolve(data)
  })
}
// TODO: 子应用注册格式，仅供参考 mock
export function getMenuList() {
  return new Promise((resolve, reject) => {
    const data = [
      {
        service_host: 'dap',
        name: 'dap',
        entry: process.env.NODE_ENV === 'production' ? 'http://10.50.120.5:38449' : '//localhost:8082' // window.location.origin + '/femc' // localhost:7099'
      }
      // {
      //   service_host: 'mark',
      //   name: 'mark',
      //   entry: process.env.NODE_ENV === 'production' ? '10.50.120.5:32858' : 'http://10.50.120.5:32858/image-mark'
      // },
      // {
      //   service_host: 'visual',
      //   name: 'visual',
      //   entry: process.env.NODE_ENV === 'production' ? '10.50.120.5:33972' : 'http://10.50.120.5:33972/visual'
      // }
      // { name: 'vue admin', entry: '//localhost:9428', render, activeRule: genActiveRule('/admin') },
    ]
    resolve(data)
  })
}

