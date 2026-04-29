/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 15:55:54
 * @LastEditors: lym
 * @LastEditTime: 2024-03-29 11:03:30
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

const { homeName } = config

Vue.use(Router)
const router = new Router({
  routes: routes,
  mode: 'history',
  base: process.env.BASE_URL
})
const LOGIN_PAGE_NAME = 'login'
// TODO:把子应用路径和白名单整合在一起了，这里可以看情况分开
const whiteList = [
  '/enhance',
  '/apc',
  '/mark',
  '/app',
  '/visual',
  '/batchenhance',
  '/videoframe'
] // no redirect whitelist
// 下面都是遗留代码

// 路由白名单之：子应用路径
// const subApp_ROUTE = ['/sub-apx']

// TODO:这块的钩子函数逻辑根据自己需要写，这里只是个基础实现
router.beforeEach((to, from, next) => {
  async function ne() {
    let token = getToken()
    token = '1234442'
    if (token && to.name === undefined) {
    // 已登录，子页面以及未知页面
      next() // 跳转
    } else if (!token && to.name !== LOGIN_PAGE_NAME) {
    // 未登录且要跳转的页面不是登录页
      next({
        name: LOGIN_PAGE_NAME // 跳转到登录页
      })
    } else if (!token && to.name === LOGIN_PAGE_NAME) {
    // 未登陆且要跳转的页面是登录页
      next() // 跳转
    } else if (token && to.name === LOGIN_PAGE_NAME) {
      // 已登录且要跳转的页面是登录页
      next({
        path: '/' + homeName // 跳转到homeName页
      })
    } else {
    // 已登录 要跳转的 页面不是 登录页面
      if (store.state.paasUser.hasGetInfo) {
      // 已经含有用户信息
      // vuex 中state的user 模块 hasGetInfo 为true
        next()
      } else {
        try {
          // await store.dispatch('paasUser/getUserInfo')
          // await store.dispatch('paasUser/getClusters')
          next()
        } catch (error) {
          setToken('')
          next()
          // window.location.href = '/login'
          // next({
          //   name: LOGIN_PAGE_NAME // 跳转到登录页
          // })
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
