/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 15:55:54
 * @LastEditors: Tentel
 * @LastEditTime: 2022-05-06 12:55:44
 */
// TODO: 构建最基础的路由，其中HOME是个和应用容器同价的父页面view
import NF from '@/views/system/404.vue'
import Home from '@/views/single-page/home/home.vue'
import Login from '@/views/login/index.vue'
import Welcome from '@/views/system/welcome.vue'

export default [
  { path: '/', redirect: '/dap' },
  {
    path: '/console-login',
    name: 'console-login',
    meta: {
      title: 'Login - 登录',
      hideInMenu: true,
      p: true
    },
    component: Login
  },
  {
    path: '/404',
    name: '404',
    meta: {
      title: '404',
      hideInMenu: true,
      p: true
    },
    component: NF
  },
  {
    path: '/welcome',
    name: 'welcome',
    component: Welcome,
    meta: {
      hideInMenu: true,
      title: 'huanyi',
      notCache: true,
    }
  },
  {
    path: '/home',
    name: 'home',
    component: Home,
    meta: {
      home: true,
      hideInMenu: true,
      title: '首页',
      notCache: true,
      icon: 'md-home'
    }
  }
]
