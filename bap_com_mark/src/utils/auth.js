/*
 * @Author: zj.wang
 * @Date: 1985-10-26 16:15:00
 * @LastEditors: mayako
 * @LastEditTime: 2020-08-18 11:19:22
 * @Description:
 */
import Cookies from 'js-cookie'

import { PPREFIX } from '@/plugins/storage'

const TokenKey = 'token'

const loginType = 'login-type'
export function getToken() {
  return Cookies.get(PPREFIX + TokenKey)
}

export function getLoginType() {
  return Cookies.get(loginType)
}

export function setToken(token) {
  return Cookies.set(PPREFIX + TokenKey, token)
}

export function removeToken() {
  // return Cookies.remove(TokenKey)
}
