/*
 * @Description: 图像增强api
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-05 14:12:13
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-21 11:05:01
 */
import request from '@/utils/request'
import { version } from './config'

/**
 * 创建批量增强任务
 * @param {String} spaceId
 * @param {file} data
*/
export function createEnhanceTask(spaceId, data) {
  return request({
    url: `${version}/spaces/${spaceId}/enhancement/task`,
    method: 'post',
    data
  })
}

/**
 * 查看批量增强任务状态
 * @param {String} spaceId
 * @param {file} data
*/
export function getEnhanceTaskStatus(spaceId, params) {
  return request({
    url: `${version}/spaces/${spaceId}/enhancement/task`,
    method: 'get',
    params
  })
}

/**
 * 获取工作台图片列表-分页
 * @param {String} spaceId
 * @param {file} data
*/
export function getImageList(spaceId, workspaceId, params) {
  return request({
    url: `${version}/spaces/${spaceId}/dataspace/${workspaceId}/files`,
    method: 'get',
    params
  })
}

/**
 * 获取增强结果列表-分页
 * @param {String} spaceId
 * @param {file} data
*/
export function getEnhancedImageList(spaceId, enhancementTaskId, params) {
  return request({
    url: `${version}/spaces/${spaceId}/enhancement/task/${enhancementTaskId}/file_list`,
    method: 'get',
    params
  })
}

/**
 * 删除增强任务
 * @param {String} spaceId
 * @param {file} enhancementTaskId
*/
export function deleteEnhancedTask(spaceId, enhancementTaskId) {
  return request({
    url: `${version}/spaces/${spaceId}/enhancement/task/${enhancementTaskId}`,
    method: 'delete'
  })
}

/**
 * 迁移增强结果到工作台
 * @param {String} spaceId
 * @param {file} enhancementTaskId
 * @param {file} data
*/
export function removeEnhancedResule(spaceId, enhancementTaskId, data) {
  return request({
    url: `${version}/spaces/${spaceId}/enhancement/task/${enhancementTaskId}/dataspace`,
    method: 'post',
    data
  })
}

/**
 * 更新状态
 * @param {String} spaceId
 * @param {file} enhancementTaskId
 * @param {file} data
*/
export function updateTask(spaceId, enhancementTaskId, data) {
  return request({
    url: `${version}/spaces/${spaceId}/enhancement/task/${enhancementTaskId}`,
    method: 'PATCH',
    data
  })
}

/**
 * 获取资源配置
 * @param {String} spaceId
*/
export function getUserConf(spaceId) {
  return request({
    url: `${version}/spaces/${spaceId}/resources`,
    method: 'get'
  })
}
export function getSpec() {
  return request({
    url: `${version}/quota/spec/all`,
    method: 'get'
  })
}
