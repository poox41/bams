/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-04-15 15:26:28
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-06-08 14:11:43
 */
import { getLicenseStatus } from "@/services/license.service";
import NProgress from "nprogress"; // progress bar
import { cloneDeep } from "lodash";
import Cookies from 'js-cookie';
import AuthService from "@/services/auth.service";
import router from "./router/index.js"; // eslint-disable-line
import StorageService from "./services/storage.service";
import PermissionService from "./services/permission.service";
import store from "./store";
import "nprogress/nprogress.css"; // progress bar style
// import getPageTitle from '@/utils/get-page-title'

NProgress.configure({ showSpinner: false }); // NProgress Configuration
// 白名单
const whiteList = ["/login", "/license/activate"];
// 面包屑
const setBread = (to) => {
  const curList = cloneDeep(store.state.router.breadcrumbList);
  const {
 path, name, meta, params
} = to;
  if (!meta.type) {
    return;
  }
  if (params.breadLabel) {
    meta.label = params.breadLabel;
  }
  let list = [{ path, name, label: meta.label }];
  if (to.name !== to.meta.type) {
    const has = curList.findIndex(i => i.name === to.name);
    if (has === -1) {
      curList.push(...list);
    } else {
      curList.splice(has + 1);
    }
    list = curList;
  }
  store.dispatch("router/setBreadcrumbList", list);
  StorageService.saveBread(list);
};
// 路由跳转
const routergo = (res, routerTT, next, to) => {
  if (to.path === "/welcome") {
    next();
  }
  if (to.path !== "/") {
    store.dispatch("router/setActiveName", to.meta.type);
  }
  setBread(to);
  // 主控台进入，有租户无项目组情况
  if (!res) {
    const isUserView = window.localStorage.getItem("USER_INFO_VIEWER");
    if (isUserView === "false") {
      next();
      return;
    }
    store.set("permission/error_info", "noSpace");
    StorageService.saveErrorInfo("noSpace");
    next("/welcome");
    return;
  }
  const menuList = res.permissions;
  const status = res.role_status; // true，false表示启用与禁用，null表示租户未绑定
  if (status === false) {
    store.set("permission/error_info", "disable");
    StorageService.saveErrorInfo("disable");
    next("/welcome");
  } else if (status === null) {
    store.set("permission/error_info", "noMenu");
    StorageService.saveErrorInfo("noMenu");
    next("/welcome");
  } else if (menuList.length) {
    // if (to.path === '/') {
    //   const routerName = menuList[0].menu[0].route_name;
    //   routerTT.history.push({ name: routerName });
    //   store.dispatch('router/setActiveName', routerName);
    // } else {
    next();
    // }
  } else {
    store.set("permission/error_info", "noMenu");
    StorageService.saveErrorInfo("noMenu");
    next("/welcome");
  }
  // if (to.path !== '/') {
  //   store.dispatch('router/setActiveName', to.meta.type);
  // }
  // setBread(to);
};

export default function unregister(newRouter) {
  let routerTT = {};
  if (!newRouter) {
    routerTT = router();
  } else {
    routerTT = newRouter;
  }
  window.routerTT = routerTT;
  const event = routerTT.beforeEach(async(to, from, next) => {
    // start progress bar
    NProgress.start();
    // set page title
    // document.title = getPageTitle(to.meta.title)
    const token = StorageService.getToken();
    const isActivatePage = to.path === '/license/activate';
    if (isActivatePage) {
      next(); // 任何状态都能访问激活页面
      NProgress.done();
      return;
    }
    // License 校验逻辑
    try {
      console.log('license check start ====== ');
      const { data } = await getLicenseStatus();
      console.log('license check data ====== ', data);
      if (data.status === false && to.path !== '/license/activate') {
        console.log('license check end  ====== ');
        // 强制跳转到激活页
        next('/license/activate');
        NProgress.done();
        return;
      }
    } catch (e) {
      // 网络或后端报错也跳转激活页
      console.log('license check error  ====== ');
      if (to.path !== '/license/activate') {
        next('/license/activate');
        NProgress.done();
        return;
      }
    }
    if (token && String(token) !== "null") {
      if (to.path === "/login" || to.path === "/console-login" || to.path === "/license/activate") {
        if (!window.__POWERED_BY_QIANKUN__) { // eslint-disable-line
          // console.log('有token-非qiankun');
          next();
        }
        next();
        NProgress.done();
      } else if (!window.__POWERED_BY_QIANKUN__) { // eslint-disable-line
          const hollyToken = Cookies.get("hollyToken");
          if (hollyToken) {
            // 从用户控制台跳转过来的界面，有hollyToken
            await AuthService.getUserInfo();
          }
          // console.log('有token-页面访问-非qiankun');
          next();
          store.dispatch("router/setActiveName", to.meta.type);
          setBread(to);
        } else {
          // console.log('有token-页面访问-qiankun');
          const permission = window.localStorage.getItem("PERMISSION");
          if (permission && permission !== "{}") {
            // console.log('有token-页面访问-qiankun-已经有路由');
            const res = JSON.parse(permission);
            routergo(res, routerTT, next, to);
          } else {
            // console.log('有token-页面访问-qiankun-没有路由');
            const spacetemp = window.localStorage.getItem("SPACE");
            if (spacetemp && spacetemp !== "{}" && spacetemp !== "undefined") {
              const spaceInfo = JSON.parse(
                window.localStorage.getItem("SPACE")
              );
              await AuthService.getUserInfo();
              await PermissionService.getPermission(spaceInfo.id);
              const res = store.state.permission.permission;
              routergo(res, routerTT, next, to);
            } else {
              // await AuthService.getUserInfo();
              const userInfo = window.localStorage.getItem("USERINFO");
              if (userInfo) {
                // if (store)
                store.dispatch("auth/setUserInfo", JSON.parse(userInfo));
              } else {
                await AuthService.getUserInfo();
              }
              routergo("", routerTT, next, to);
            }
          }
        }
    } else {
      console.log("no");
      // 无token
      if (whiteList.indexOf(to.path) !== -1) {
        // console.log('无token-白名单');
        next();
      } else {
        // console.log('无token-非白名单-非qiankun');
        if (!window.__POWERED_BY_QIANKUN__) {  // eslint-disable-line
          next("/login");
          NProgress.done();
        } else {
          // console.log('无token-非白名单-qiankun');
          window.history.pushState({}, "登录", "/dap-login");
          NProgress.done();
        }
      }
    }
  });

  routerTT.afterEach(() => {
    // finish progress bar
    NProgress.done();
  });
  return event;
}
