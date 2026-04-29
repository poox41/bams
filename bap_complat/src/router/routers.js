/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 15:55:54
 * @LastEditors: lym
 * @LastEditTime: 2024-03-29 11:02:04
 */
// TODO: 构建最基础的路由，其中HOME是个和应用容器同价的父页面view
import NF from '@/views/system/404.vue'
import Home from '@/views/single-page/home/home.vue'

export default [
  { path: '/', redirect: '/microservice/complat/enhance' },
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
