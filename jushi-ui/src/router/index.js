import { createRouter, createWebHistory } from 'vue-router'
const routes = [
  { path: '/', redirect: '/overview' },
  { path: '/overview', name: 'overview', component: () => import('@/views/Overview.vue'), meta: { title: '资源总览', icon: '▥' } },
  { path: '/create', name: 'create', component: () => import('@/views/CreateDeploy.vue'), meta: { title: '创建实例', icon: '＋' } },
  { path: '/deployments', name: 'deployments', component: () => import('@/views/Deployments.vue'), meta: { title: '实例管理', icon: '▤' } },
  { path: '/retrieve', name: 'retrieve', component: () => import('@/views/Retrieve.vue'), meta: { title: '精准查询', icon: '⌕' } },
  { path: '/ports', name: 'ports', component: () => import('@/views/Ports.vue'), meta: { title: '封闭端口', icon: '▣' } },
  { path: '/gpu', name: 'gpu', component: () => import('@/views/GpuMetrics.vue'), meta: { title: '显存采集', icon: '▥' } },
  { path: '/cluster', name: 'cluster', component: () => import('@/views/Cluster.vue'), meta: { title: '集群信息', icon: '◎' } },
  { path: '/api-map', name: 'api-map', component: () => import('@/views/ApiMap.vue'), meta: { title: '接口映射', icon: '◇' } }
]
export default createRouter({ history: createWebHistory(), routes })
export { routes }
