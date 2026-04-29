/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-09-03 10:42:46
 * @LastEditors: mayako
 * @LastEditTime: 2020-03-03 18:54:41
 */
import Mock from 'mockjs'
import { param2Obj } from '../src/utils'

import { login, logout, getUserInfo } from './login'
import {
  getTableData,
  getDragList,
  uploadImage,
  getOrgData,
  getTreeSelectData
} from './data'
import {
  getMessageInit,
  getContentByMsgId,
  hasRead,
  removeReaded,
  restoreTrash,
  messageCount
} from './user'

const mocks = [
  { url: '/login', type: 'post', response: login },
  { url: '/logout', type: 'post', response: logout },
  { url: '/get_info', type: 'get', response: getUserInfo },
  { url: '/get_table_data', type: 'get', response: getTableData },
  { url: '/get_drag_list', type: 'get', response: getDragList },
  { url: '/image/upload', type: 'get', response: uploadImage },
  { url: '/message/init', type: 'get', response: getMessageInit },
  { url: '/message/content', type: 'get', response: getContentByMsgId },
  { url: '/message/has_read', type: 'get', response: hasRead },
  { url: '/message/remove_readed', type: 'get', response: removeReaded },
  { url: '/message/restore', type: 'get', response: restoreTrash },
  { url: '/message/count', type: 'get', response: messageCount },
  {
    url: '/save_error_logger',
    type: 'post',
    response: 'success'
  },
  {
    url: '/get_org_data',
    type: 'get',
    response: getOrgData
  },
  {
    url: '/get_tree_select_data',
    type: 'get',
    response: getTreeSelectData
  },
  {
    url: '/lang',
    type: 'get',
    response: () => ({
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
    })
  },
  {
    url: '/menu',
    type: 'get',
    response: () => ({
      data: [

      ]
    })
  }
]
// for front mock
// please use it cautiously, it will redefine XMLHttpRequest,
// which will cause many of your third-party libraries to be invalidated(like progress event).
export function mockXHR() {
  // mock patch
  // https://github.com/nuysoft/Mock/issues/300
  Mock.XHR.prototype.proxy_send = Mock.XHR.prototype.send
  Mock.XHR.prototype.send = function () {
    if (this.custom.xhr) {
      this.custom.xhr.withCredentials = this.withCredentials || false

      if (this.responseType) {
        this.custom.xhr.responseType = this.responseType
      }
    }
    this.proxy_send(...arguments)
  }

  function XHR2ExpressReqWrap(respond) {
    return function (options) {
      let result = null
      if (respond instanceof Function) {
        const { body, type, url } = options
        // https://expressjs.com/en/4x/api.html#req
        result = respond({
          method: type,
          body: JSON.parse(body),
          query: param2Obj(url)
        })
      } else {
        result = respond
      }
      return Mock.mock(result)
    }
  }

  for (const i of mocks) {
    Mock.mock(new RegExp(i.url), i.type || 'get', XHR2ExpressReqWrap(i.response))
  }
}

// for mock server
const responseFake = (url, type, respond) => ({
  url: new RegExp(`${process.env.VUE_APP_BASE_API}${url}`),
  type: type || 'get',
  response(req, res) {
    res.json(Mock.mock(respond instanceof Function ? respond(req, res) : respond))
  }
})

export default mocks.map((route) => {
  console.log(route.url, route.type)
  return responseFake(route.url, route.type, route.response)
})
