import { createRouter, createWebHistory } from 'vue-router'
import Login from '../pages/Login.vue'
import LicenseAdmin from '../pages/LicenseAdmin.vue'
const AppLayout = () => import('../layouts/AppLayout.vue')
const LicenseRegister = () => import('../pages/LicenseRegister.vue')
const MonitorOverview = () => import('../pages/MonitorOverview.vue') // ⭐ 新增

const routes = [
  // 公开页（不进侧边栏）
  { path: '/login', name: 'Login', component: Login, meta: { public: true } },
  { path: '/license/register', name: 'LicenseRegister', component: LicenseRegister, meta: { public: true } },

  // 带侧边栏的主框架
  {
    path: '/',
    component: AppLayout,
    children: [
      { path: '', redirect: '/license/admin' },
      { path: 'license/admin', name: 'LicenseAdmin', component: LicenseAdmin },

      { path: 'monitor/overview', name: 'MonitorOverview', component: MonitorOverview },
      {
        path: '/monitor/targets',
        name: 'MonitorTargets',
        component: () => import('../pages/monitor/MonitorTargets.vue')
      },
      {
        path: '/monitor/contacts',
        name: 'MonitorContacts',
        component: () => import('../pages/monitor/MonitorContacts.vue')
      },
      // 可选：告警历史
      {
        path: '/monitor/alerts',
        name: 'MonitorAlerts',
        component: () => import('../pages/monitor/MonitorAlerts.vue')
      },
    ]
  },

  // 兜底
  { path: '/:pathMatch(.*)*', redirect: '/license/admin' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 登录守卫：公开页直接放行，其余需要 token
router.beforeEach((to, from, next) => {
  if (to.meta?.public) return next()
  const token = localStorage.getItem('token')
  if (!token) return next({ path: '/login', query: { redirect: to.fullPath } })
  next()
})

export default router
