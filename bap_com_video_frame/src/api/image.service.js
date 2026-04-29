/*
 * @Description: 图像增强api
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-05 14:12:13
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-01 10:15:37
 */
import request from '@/utils/request'
import { version } from './config'

/**
 * 创建批量增强任务
 * @param {String} spaceId
 * @param {file} data
*/
export function createVideoTask(spaceId, data) {
  return request({
    url: `${version}/spaces/${spaceId}/videoframe/task`,
    method: 'post',
    data
  })
}

/**
 * 查看视频抽帧任务状态
 * @param {String} spaceId
 * @param {file} data
*/
export function getVideoTaskStatus(spaceId, params) {
  return request({
    url: `${version}/spaces/${spaceId}/videoframe/task`,
    method: 'get',
    params
  })
}

/**
 * 获取工作台视频列表-不分页
 * @param {String} spaceId
 * @param {file} data
*/
export function getImageList(spaceId, workspaceId, params) {
  return request({
    url: `${version}/spaces/${spaceId}/dataspace/${workspaceId}/file_list`,
    method: 'get',
    params
  })
}

/**
 * 获取视频结果列表-分页
 * @param {String} spaceId
 * @param {file} data
*/
export function getVideoImageList(spaceId, videoTaskId, params) {
  return request({
    url: `${version}/spaces/${spaceId}/videoframe/task/${videoTaskId}/file_list`,
    method: 'get',
    params
  })
}

/**
 * 删除抽帧任务(结果)
 * @param {String} spaceId
 * @param {file} videoTaskId
*/
export function deleteVideoTask(spaceId, videoTaskId) {
  return request({
    url: `${version}/spaces/${spaceId}/videoframe/task/${videoTaskId}`,
    method: 'delete'
  })
}

/**
 * 迁移抽帧图片到工作台
 * @param {String} spaceId
 * @param {file} videoTaskId
 * @param {file} data
*/
export function removeVideoResult(spaceId, videoTaskId, data) {
  return request({
    url: `${version}/spaces/${spaceId}/videoframe/task/${videoTaskId}/dataspace`,
    method: 'post',
    data
  })
}

/**
 * 更新状态
 * @param {String} spaceId
 * @param {file} videoTaskId
 * @param {file} data
*/
export function updateTask(spaceId, videoTaskId, data) {
  return request({
    url: `${version}/spaces/${spaceId}/videoframe/task/${videoTaskId}`,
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
