/*
 * @Description: 图像增强api
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-05 14:12:13
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-25 16:26:07
 */
import request from '@/utils/request'
import { version } from './config'

/**
 * 保存图片
 * @param {String} spaceId
 * @param {String} workspaceId
 * @param {String} fileName
 * @param {file} data
*/
export function save(spaceId, workspaceId, fileName, data) {
  return request({
    url: `${version}/spaces/${spaceId}/dataspace/${workspaceId}/${fileName}/save`,
    method: 'post',
    data,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 获取任务图片list
 * @param {String} spaceId
 * @param {String} annotationId
*/
export function getAnnotationImageList(spaceId, annotationId) {
  return request({
    url: `${version}/spaces/${spaceId}/annotation_task/file/${annotationId}`,
    method: 'get'
  })
}

/**
 * 获取工作台图片列表
 * @param {String} spaceId
 * @param {String} workspaceId
 * @param {String} fileType (image , text , video , audio ) 四种
*/
export function getWorkspaceImageList(spaceId, workspaceId, fileType) {
  return request({
    url: `${version}/spaces/${spaceId}/dataspace/${workspaceId}/tool_files/${fileType}`,
    method: 'get'
  })
}

/**
 * 获取工作区文件详情接口
 * @param {String} spaceId
 * @param {String} workspaceId
 * @param {String} fileName
*/
export function getFileDetail(spaceId, workspaceId, fileName) {
  return request({
    url: `${version}/spaces/${spaceId}/dataspace/${workspaceId}/file/${fileName}`,
    method: 'get'
  })
}

/**
 * 图片复位
 * @param {String} spaceId
 * @param {String} workspaceId
 * @param {String} data
*/
export function resetImage(spaceId, workspaceId, data) {
  return request({
    url: `${version}/spaces/${spaceId}/dataspace/${workspaceId}/reset`,
    method: 'patch',
    data
  })
}
