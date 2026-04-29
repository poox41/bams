/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-03-23 14:13:45
 * @LastEditors: lym
 * @LastEditTime: 2024-04-09 13:45:51
 */
import request from '@/utils/request'
import { version } from './config'

// 自定义主题获取
export function getStyleOption() {
  return request({
    url: `${version}/settings/theme`,
    method: 'get'
  })
}
// 登录
export function userLogin(data) {
  return request({
    url: `${version}/openlogin`,
    method: 'post',
    data
  })
}
// 按钮组
export function getWorkspaceTools(spaceId, workspaceId, taskType) {
  return request({
    url: `${version}/spaces/${spaceId}/dataspace/${workspaceId}/toolbar/${taskType}`,
    method: 'get'
  })
}
// 获取组件地址
export function getComponentAdress() {
  return request({
    url: `${version}/micro?service_type=child`,
    method: 'get'
  })
}

/**
 * 获取标注详情-工作台入口
 * @param {String} spaceId
 * @param {String} annotationId
*/
export function getAnnotationDetail(spaceId, annotationId) {
  return request({
    url: `${version}/spaces/${spaceId}/annotation_task/detail/${annotationId}`,
    method: 'get'
  })
}

// 语言
export function lang(data) {
  return new Promise((resolve, reject) => {
    const data = {
      zh: {
        sidebar: {
          apc: '文档功能'
        }
      },
      en: {
        sidebar: {
          apc: 'docApc'
        }
      }
    }
    resolve(data)
  })
}
// TODO: 子应用注册格式，仅供参考 mock
export function getMenuList() {
  return new Promise((resolve, reject) => {
    const data = [
      {
        service_host: 't_img_enhancement',
        service_name: 't_img_enhancement',
        entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/enhanceRes' : '//localhost:8699/microservice/complat' // window.location.origin + '/femc' // localhost:7099'
      },
      {
        service_host: 't_img_detect',
        service_name: 't_img_detect',
        entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/markRes' : '//localhost:8799/microservice/complat' // window.location.origin + '/femc' // localhost:7099'
      },
      {
        service_host: 't_img_detect',
        service_name: 't_text_detect',
        entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/markRes' : '//localhost:8799/microservice/complat' // window.location.origin + '/femc' // localhost:7099'
      },
      {
        service_host: 't_img_detect',
        service_name: 't_img_classification',
        entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/markRes' : '//localhost:8799/microservice/complat' // window.location.origin + '/femc' // localhost:7099'
      }, {
        service_host: 't_video_draw_frame',
        service_name: 't_video_draw_frame',
        entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/videoframeRes' : '//localhost:9199/microservice/complat' // window.location.origin + '/femc' // localhost:7099'
      }, {
        service_host: 't_img_detect',
        service_name: 't_text_classification',
        entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/markRes' : '//localhost:8799/microservice/complat' // window.location.origin + '/femc' // localhost:7099'
      }, {
        service_host: 't_batch_img_enhancement',
        service_name: 't_batch_img_enhancement',
        entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/batchenhanceRes' : '//localhost:8899/microservice/complat' // window.location.origin + '/femc' // localhost:7099'
      }, {
        service_host: 't_visual',
        service_name: 't_visual',
        entry: process.env.NODE_ENV === 'production' ? window.location.origin + '/microservice/complat/visualRes' : '//localhost:8599/microservice/complat/flow' // window.location.origin + '/femc' // localhost:7099'
      }
      // { name: 'vue admin', entry: '//localhost:9428', render, activeRule: genActiveRule('/admin') },
    ]
    resolve(data)
  })
}

