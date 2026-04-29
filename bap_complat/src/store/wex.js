/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-12-20 14:29:51
 * @LastEditors: mayako
 * @LastEditTime: 2021-08-03 14:35:59
 */
import {
  Wex
} from 'mayako-wex'

window.wex = new Wex().init({
  state: {
    userToken: '张三三',
    node: '',
    lang: window.localStorage.getItem('PAAS_LANG') || 'zh-CN',
    authAlert: false,
    mfAuth: {},
    tokenEvent: false
  },
  Mutation: {
    setNode: ({
      setState,
      args
    }) => {
      setState('node', args[0])
    },
    setTokenEvent: ({
      setState,
      args
    }) => {
      setState('tokenEvent', args[0])
    },
    setAuthAlert: ({
      setState,
      args
    }) => {
      setState('authAlert', args[0])
    },
    setMfAuth: ({
      setState,
      args
    }) => {
      setState('mfAuth', args[0])
    },
    setLang: ({
      setState,
      args
    }) => {
      setState('lang', args[0])
    }
  }
})
