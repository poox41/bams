/*
 * @Description: 权限
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-08-02 10:45:44
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-04 15:43:35
 */
import Layout from '@/layout'

const permissionsRouter = {
  path: '/permissions',
  component: Layout,
  children: [
    {
      path: 'userManagement',
      component: () => import('@/views/permissions/user-management/index'),
      name: 'UserManagement',
      meta: {
        title: 'userManagement',
        icon: 'iconfont iconyonghuguanli',
        group: '权限'
      }
    },
    {
      path: 'cluster-authorization',
      component: () => import('@/views/permissions/cluster-authorization/index'),
      name: 'clusterAuthorization',
      meta: {
        title: '集群授权',
        icon: 'iconfont iconjiqunshouquan',
        group: '权限'
      }
    }
  ]
}
export default permissionsRouter
