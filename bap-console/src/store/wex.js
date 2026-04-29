/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-12-20 14:29:51
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-22 13:39:16
 */
import {
  Wex
} from 'mayako-wex'

window.wex = new Wex().init({
  state: {
    userToken: '',
    lang: window.localStorage.getItem('PAAS_LANG') || 'zh-CN',
    tokenEvent: false,
    spaceSelect: {} // 租户切换
  },
  Mutation: {
    setTokenEvent: ({
      setState,
      args
    }) => {
      setState('tokenEvent', args[0])
    },
    setLang: ({
      setState,
      args
    }) => {
      setState('lang', args[0])
    },
    setSpaceEvent: ({
      setState,
      args
    }) => {
      setState('spaceSelect', args[0])
    }
  }
})
