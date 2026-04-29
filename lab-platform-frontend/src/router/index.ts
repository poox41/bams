import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { ROUTE_NAMES } from '@/constants/route-names'
import { setupRouterGuards } from './guards'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/login',
  },
  {
    path: '/login',
    name: ROUTE_NAMES.LOGIN,
    component: () => import('@/views/auth/LoginView.vue'),
    meta: {
      title: '登录',
      public: true,
    },
  },

  {
    path: '/student',
    component: () => import('@/layouts/StudentLayout.vue'),
    meta: {
      requiresAuth: true,
      role: 'student',
    },
    children: [
      {
        path: '',
        redirect: '/student/home',
      },
      {
        path: 'home',
        name: ROUTE_NAMES.STUDENT_HOME,
        component: () => import('@/views/student/StudentHomeView.vue'),
        meta: {
          title: '学生首页',
          menuKey: 'student-home',
          requiresAuth: true,
          role: 'student',
        },
      },
      {
        path: 'projects',
        name: ROUTE_NAMES.STUDENT_PROJECTS,
        component: () => import('@/views/student/StudentProjectsView.vue'),
        meta: {
          title: '实验项目',
          menuKey: 'student-projects',
          requiresAuth: true,
          role: 'student',
        },
      },
      {
        path: 'launch/:id',
        name: ROUTE_NAMES.STUDENT_LAUNCH,
        component: () => import('@/views/student/StudentLaunchView.vue'),
        meta: {
          title: '环境启动',
          requiresAuth: true,
          role: 'student',
          hiddenInMenu: true,
        },
      },
      {
        path: 'records',
        name: ROUTE_NAMES.STUDENT_RECORDS,
        component: () => import('@/views/student/StudentRecordsView.vue'),
        meta: {
          title: '我的实验记录',
          menuKey: 'student-records',
          requiresAuth: true,
          role: 'student',
        },
      },
    ],
  },

  {
    path: '/admin',
    component: () => import('@/layouts/AdminLayout.vue'),
    meta: {
      requiresAuth: true,
      role: 'admin',
    },
    children: [
      {
        path: '',
        redirect: '/admin/overview',
      },
      {
        path: 'overview',
        name: ROUTE_NAMES.ADMIN_OVERVIEW,
        component: () => import('@/views/admin/AdminOverviewView.vue'),
        meta: {
          title: '平台总览',
          menuKey: 'admin-overview',
          requiresAuth: true,
          role: 'admin',
        },
      },
      {
        path: 'users',
        name: ROUTE_NAMES.ADMIN_USERS,
        component: () => import('@/views/admin/AdminUsersView.vue'),
        meta: {
          title: '用户管理',
          menuKey: 'admin-users',
          requiresAuth: true,
          role: 'admin',
        },
      },
      {
        path: 'templates',
        name: ROUTE_NAMES.ADMIN_TEMPLATES,
        component: () => import('@/views/admin/AdminTemplatesView.vue'),
        meta: {
          title: '模板管理',
          menuKey: 'admin-templates',
          requiresAuth: true,
          role: 'admin',
        },
      },
      {
        path: 'environments',
        name: ROUTE_NAMES.ADMIN_ENVIRONMENTS,
        component: () => import('@/views/admin/AdminEnvironmentsView.vue'),
        meta: {
          title: '环境实例管理',
          menuKey: 'admin-environments',
          requiresAuth: true,
          role: 'admin',
        },
      },
      {
        path: 'monitor',
        name: ROUTE_NAMES.ADMIN_MONITOR,
        component: () => import('@/views/admin/AdminMonitorView.vue'),
        meta: {
          title: 'GPU/节点监控',
          menuKey: 'admin-monitor',
          requiresAuth: true,
          role: 'admin',
        },
      },
      {
        path: 'audit',
        name: ROUTE_NAMES.ADMIN_AUDIT,
        component: () => import('@/views/admin/AdminAuditView.vue'),
        meta: {
          title: '审计日志',
          menuKey: 'admin-audit',
          requiresAuth: true,
          role: 'admin',
        },
      },
    ],
  },

  {
    path: '/:pathMatch(.*)*',
    redirect: '/login',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

setupRouterGuards(router)

export default router
