/*
 * @Description  : 用户信息
 * @Author       : luqing
 * @Date         : 2020-08-04 13:58:39
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-09-28 17:15:06
 */
import { Login, GetInfo } from '@/api/user'
import { resetRouter } from '@/router'
import { _localStorage } from '@/plugins/storage'
import { PermissionModel } from '@/utils/get-cmp'

const state = {
  userName: '',
  email: '',
  name: '',
  isAdmin: true,
  userPermissions: {},
  roles: [],
  permission: {}
}

const mutations = {
  setEmail (state, data) {
    state.email = data
  },
  setIsAdmin (state, data) {
    // 同步用户身份
    _localStorage.is_admin = data
    state.isAdmin = data
  },
  setUserPermissions(state, data) {
    state.userPermissions = data
  },
  setUserName (state, name) {
    state.name = name
  },
  SET_NAME: (state, name) => {
    state.name = name
  },
  SET_AVATAR: (state, avatar) => {
    state.avatar = avatar
  },
  SET_ROLES: (state, roles) => {
    state.roles = roles
  },
  SET_PERMISSION: (state, data) => {
    state.permission = data
  }
}

const actions = {
  // user login 正常业务逻辑
  login({ commit }, userInfo) {
    const { username, password } = userInfo
    return new Promise((resolve, reject) => {
      Login({
        username: username.trim(),
        password: password
      })
        .then((response) => {
          const { data } = response
          if (data) {
            _localStorage.token = data
          }
          resolve()
        })
        .catch((error) => {
          reject(error)
        })
    })
  },
  // get user info
  getInfo({ commit }) {
    const token = _localStorage.token
    return new Promise((resolve, reject) => {
      GetInfo(token)
        .then((res) => {
          // debugger
          const data = res.data
          _localStorage.user = JSON.stringify(res.data)
          commit('setUserName', data.username)
          commit('setEmail', data.email)
          commit('setIsAdmin', data.is_admin)
          commit('setUserPermissions', data.user_permissions)
          let p = []
          if (data.user_permissions) {
            p = new PermissionModel({ role: data.user_permissions.role })
          } else {
            p = new PermissionModel({ role: 'cluster-viewer' })
          }
          commit('SET_PERMISSION', p)
          commit('setHasGetInfo', true)
          resolve(data)
        })
        .catch((error) => {
          reject(error)
        })
    })
  },
  getGatewayDomain() {
    const token = _localStorage.token
    return new Promise((resolve, reject) => {
      GetInfo(token)
        .then((response) => {
          const { gateway_domain } = response.data.config
          _localStorage.gateway_domain = gateway_domain
          // 新增 isAdmin 字段，如果是 admin ，可以看到并操作 license，否则无法看到 license
          // 这里需要使用到动态路由
          const { is_admin } = response.data.user
          _localStorage.is_admin = is_admin
          resolve()
        })
        .catch((error) => {
          reject(error)
        })
    })
  },
  // user logout
  logout({ dispatch }) {
    return new Promise((resolve) => {
      _localStorage.clear()
      resetRouter()
      dispatch('tagsView/delAllViews', null, { root: true })
      resolve()
    })
  },
  resetToken({ commit }) {
    return new Promise((resolve) => {
      commit('SET_TOKEN', '')
      commit('SET_ROLES', [])
      _localStorage.clear()
      resetRouter()
      resolve()
    })
  }
}

export default {
  namespaced: true,
  state,
  mutations,
  actions
}
