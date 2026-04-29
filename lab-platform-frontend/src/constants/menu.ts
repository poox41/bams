import { ROUTE_NAMES } from './route-names'
import type { AppMenuItem } from '@/types/menu'

export const studentMenus: AppMenuItem[] = [
  {
    key: 'student-home',
    title: '首页',
    path: '/student/home',
    name: ROUTE_NAMES.STUDENT_HOME,
    roles: ['student'],
  },
  {
    key: 'student-projects',
    title: '实验项目',
    path: '/student/projects',
    name: ROUTE_NAMES.STUDENT_PROJECTS,
    roles: ['student'],
  },
  {
    key: 'student-records',
    title: '我的实验记录',
    path: '/student/records',
    name: ROUTE_NAMES.STUDENT_RECORDS,
    roles: ['student'],
  },
]

export const adminMenus: AppMenuItem[] = [
  {
    key: 'admin-overview',
    title: '平台总览',
    path: '/admin/overview',
    name: ROUTE_NAMES.ADMIN_OVERVIEW,
    roles: ['admin'],
  },
  {
    key: 'admin-users',
    title: '用户管理',
    path: '/admin/users',
    name: ROUTE_NAMES.ADMIN_USERS,
    roles: ['admin'],
  },
  {
    key: 'admin-templates',
    title: '模板管理',
    path: '/admin/templates',
    name: ROUTE_NAMES.ADMIN_TEMPLATES,
    roles: ['admin'],
  },
  {
    key: 'admin-environments',
    title: '环境实例管理',
    path: '/admin/environments',
    name: ROUTE_NAMES.ADMIN_ENVIRONMENTS,
    roles: ['admin'],
  },
  {
    key: 'admin-monitor',
    title: 'GPU/节点监控',
    path: '/admin/monitor',
    name: ROUTE_NAMES.ADMIN_MONITOR,
    roles: ['admin'],
  },
  // {
  //   key: 'admin-audit',
  //   title: '审计日志',
  //   path: '/admin/audit',
  //   name: ROUTE_NAMES.ADMIN_AUDIT,
  //   roles: ['admin'],
  // },
]
