/*
 * @Description: 用户主题以及用户信息
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-04 14:07:12
 * @LastEditors: Tentel
 * @LastEditTime: 2022-05-07 09:44:42
 */
import { getUserInfo } from '@/api/user'
import { _localStorage } from '@/plugins/storage'
export default {
  namespaced: true,
  state: {
    autoStyle: {
      platform_name: '',
      header_color: '#040D29',
      left_color: '#18243C',
      left_color_hover: '#2B6FFF',
      show_child_system: true
    },
    token: '',
    hasGetInfo: false, // 标识是否有用户信息
    userInfo: {}, // 用户信息
    spaces: [], // 租户列表
    space: {}, // 项目组选择
    tenant: {}, // 租户
    currentChild: 'dap', // 当前的子应用
    oauthType:'' // keycloak login need
  },
  mutations: {
    setAutoStyle(state, autoStyle) {
      state.autoStyle = autoStyle
    },
    setUserInfo(state, userInfo) {
      state.hasGetInfo = true
      state.userInfo = userInfo
    },
    setSpaces(state, spaces) {
      state.spaces = spaces
    },
    setSpace(state, space) {
      state.space = space
    },
    setTenant(state, tenant) {
      state.tenant = tenant
    },
    setToken(state, token) {
      state.token = token
    },
    setOauthType(state, token) {
      state.oauthType = token
    },
    setCurrentChild(state, currentChild) {
      state.currentChild = currentChild
    }
  },
  getters: {
    autoStyle: state => state.autoStyle,
    token: state => state.userInfo.token,
    username: state => state.userInfo.username,
    spaces: state => state.spaces,
    space: state => state.space,
    tenant: state => state.tenant,
    currentChild: state => state.currentChild,
    oauthType: state => state.oauthType
  },
  actions: {
    // 获取用户相关信息
    getUserInfo({ state, commit }) {
      return new Promise((resolve, reject) => {
        try {
          getUserInfo().then((res) => {
            _localStorage.userInfo = res
            commit('setUserInfo', res)
            resolve(res)
          }).catch((err) => {
            reject(err)
          })
        } catch (error) {
          reject(error)
        }
      })
    }
  }
}
