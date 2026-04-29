/*
 * @Description: 可视化api
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-05 14:12:13
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-07 17:16:10
 */
import request from '@/utils/request'
import { version } from './config'

export function getProjectInfo(space_id, algorithm_id) {
  return request({
    url: `${version}/spaces/${space_id}/algorithm_development/${algorithm_id}`,
    method: 'get'
  })
}
export function getCanvasInfo(space_id, algorithm_id) {
  return request({
    // url: '/demo.json',
    url: `${version}/spaces/${space_id}/algorithm/${algorithm_id}/visualize/canvas`,
    method: 'get'
  })
}
export function saveCanvasInfo(space_id, algorithm_id, data) {
  return request({
    url: `${version}/spaces/${space_id}/algorithm/${algorithm_id}/visualize/canvas`,
    method: 'post',
    data
  })
}

export function getMenu() {
  return request({
    url: `${version}/category?code=KSH0001`,
    method: 'get'
  })
}

export function getMenuList(space_id, algorithm_id, params) {
  return request({
    url: `${version}/spaces/${space_id}/algorithm/${algorithm_id}/visualize/components`,
    method: 'get',
    params
  })
}
export function getDatasets(space_id) {
  return request({
    url: `${version}/spaces/${space_id}/datasets/list`,
    method: 'get'
  })
}
export function getDatasetsVersion(space_id, name) {
  return request({
    url: `${version}/spaces/${space_id}/datasets/version/list`,
    method: 'get',
    params: { name }
  })
}
export function getUserConf(space_id) {
  return request({
    url: `${version}/spaces/${space_id}/resources`,
    method: 'get'
  })
}

export function getSpec() {
  return request({
    url: `${version}/quota/spec/all`,
    method: 'get'
  })
}

export function getComponentsInfo(space_id, algorithm_id, canvas_id) {
  return request({
    url: `${version}/spaces/${space_id}/algorithm/${algorithm_id}/canvas/${canvas_id}/log`,
    method: 'get'
  })
}
// 取消排队
export function cancel(space_id, algorithm_id, canvas_id) {
  return request({
    url: `${version}/spaces/${space_id}/algorithm/${algorithm_id}/canvas/${canvas_id}/cancel`,
    method: 'DELETE'
  })
}

// 终止训练
export function stop(space_id, algorithm_id, canvas_id) {
  return request({
    url: `${version}/spaces/${space_id}/algorithm/${algorithm_id}/canvas/${canvas_id}/stop`,
    method: 'DELETE'
  })
}

// 退出训练
export function exit(space_id, algorithm_id, canvas_id) {
  return request({
    url: `${version}/spaces/${space_id}/algorithm/${algorithm_id}/canvas/${canvas_id}`,
    method: 'DELETE'
  })
}

// 组件日志
export function componentLog(space_id, algorithm_id, canvas_id, component_id) {
  return request({
    url: `${version}/spaces/${space_id}/algorithm/${algorithm_id}/canvas/${canvas_id}/log/${component_id}`,
    method: 'get'
  })
}
