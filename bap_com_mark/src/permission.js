/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-04 17:51:42
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-06 15:10:59
 */
import router from './router'
import store from './store'
// import { Message } from 'dao-ui'
import NProgress from 'nprogress' // progress bar
import 'nprogress/nprogress.css' // progress bar style
import getPageTitle from '@/utils/get-page-title'
import { _localStorage } from '@/plugins/storage'
import { constantRoutes } from '@/router'

NProgress.configure({ showSpinner: false }) // NProgress Configuration
const whiteList = ['/image-mark']
// const whiteList = ['/login', '/auth-redirect'] // no redirect whitelist
export default function unregister(newRouter) {
  let routerTT = {}
  if (!newRouter) {
    routerTT = router()
  } else {
    routerTT = newRouter
  }
  const event = routerTT.beforeEach(async(to, from, next) => {
    // start progress bar
    NProgress.start()
    // set page title
    document.title = getPageTitle(to.meta.title)
    const token = _localStorage.token
    if (token && token !== 'null') {
      if (to.path === '/image-mark' || to.path === '/paas-login') {
        if (!window.__POWERED_BY_QIANKUN__) {
          next({ path: '/' })
        }
        NProgress.done()
      } else {
        // determine whether the user has obtained his permission roles through getInfo
        const hasRoles = Object.keys(store.getters.permission).length > 0 && Object.keys(store.getters.permission_routes).length > 0
        if (hasRoles) {
          store.commit('ACT_ROUTES', constantRoutes)
          next()
        } else {
          try {
            await store.dispatch('user/getInfo')
            await store.dispatch('permission/generateRoutes', constantRoutes)
            next()
          } catch (error) {
            await store.dispatch('user/resetToken')
            if (window.__POWERED_BY_QIANKUN__ && window.wex && !window.wex.state.tokenEvent) {
              const { setTokenEvent } = window.wex.mapMutations
              setTokenEvent(true)
            } else {
              next(`/image-mark`)
            }
            NProgress.done()
          }
        }
      }
    } else {
      if (whiteList.indexOf(to.path) !== -1) {
        // in the free login whitelist, go directly
        next()
      } else {
        // other pages that do not have permission to access are redirected to the login page.
        if (!window.__POWERED_BY_QIANKUN__) {
          next(`/image-mark`)
          NProgress.done()
        } else {
          // window.history.pushState({}, '登录', '/paas-login')
          NProgress.done()
          // window.location.href = '/login'
        }
      }
    }
  })

  routerTT.afterEach(() => {
    // finish progress bar
    NProgress.done()
  })
  return event
}

