/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-29 11:58:56
 * @LastEditors: Tentel
 * @LastEditTime: 2022-05-07 16:25:52
 */
import Vue from 'vue'
import Router from 'vue-router'
import routes from './routers'

import store from '@/store'

import {
  setToken,
  getToken,
  setTitle
} from '@/utils/index'
import config from '@/config'

import { _localStorage } from "../plugins/storage";

const { homeName } = config

Vue.use(Router)
const router = new Router({
  routes: routes,
  mode: 'history',
  base: process.env.BASE_URL
})
const LOGIN_PAGE_NAME = 'console-login'
const WELCOME_PAGE = 'welcome'
const EXTRA_USER_ROUTES = ['bindUser'] // 没有登录信息可跳转的页面
// TODO:把子应用路径和白名单整合在一起了，这里可以看情况分开
// no redirect whitelist
const whiteList = [
  '/dap',
  '/analysis',
  '/trace'
]
// 路由白名单之：子应用路径
// const subApp_ROUTE = ['/sub-apx']

// TODO:这块的钩子函数逻辑根据自己需要写，这里只是个基础实现
router.beforeEach((to, from, next) => {
  console.log(222, to)
  async function ne() {
    const token = getToken()
    if (!token) {
      if (to && to.fullPath.indexOf('session_state') > -1 && to.fullPath.indexOf('code') > -1) {
        _localStorage.keycloakcode = to.query.code;
        next();
      }
      if (to.name !== LOGIN_PAGE_NAME) {
        // 未登录且要跳转的页面不是登录页
        next({
          name: LOGIN_PAGE_NAME // 跳转到登录页
        })
      } else {
        // 未登陆且要跳转的页面是登录页
        next() // 跳转
      }
      next({
        name: LOGIN_PAGE_NAME
      })
    } else {
      if (to.name === undefined) {
        // 已登录，子页面以及未知页面
        next()
      } else if (to.name === LOGIN_PAGE_NAME) {
        // 已登录且要跳转的页面是登录页 跳转到当前应用
        window.history.pushState({}, '识别平台', `/${store.getters['user/currentChild']}`)
      } else {
        // 已登录，但是没有用户信息需要访问的页面
        if (EXTRA_USER_ROUTES.includes(to.name)) {
          next()
        } else {
          // 已登录 是否有登录信息--获取到用户信息后hasGetInfo-> true
          if (store.state.user.hasGetInfo) {
            const hasSpace = Object.keys(store.state.user.space).length > 0
            // 已经含有用户信息
            if (!hasSpace) {
              if (to.name === WELCOME_PAGE) {
                next()
              } else {
                next({
                  name: WELCOME_PAGE // 跳转到欢迎页
                })
              }

            } else {
              next()
            }
          } else {
            try {
              await store.dispatch('user/getUserInfo')
              next()
            } catch (error) {
              setToken('')
              next({
                name: LOGIN_PAGE_NAME // 跳转到登录页
              })
            }
          }
        }
      }
    }
  }
  // 子应用路由处理
  if (router.match(to.path).name === null) {
    // TODO:根据是否在白名单/子应用来处理404逻辑
    const wh = whiteList.find(i => to.path.indexOf(i) >= 0)
    if (wh === undefined) {
      next('/404')
    } else {
      ne()
    }
  } else {
    ne()
  }
})

router.afterEach((to) => {
  // 根据当前跳转的路由设置显示在浏览器标签的title
  setTitle(to, router.app)
  // iView.LoadingBar.finish()
  window.scrollTo(0, 0)
})

export default router