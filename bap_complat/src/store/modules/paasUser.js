import { getClusters } from '@/api/user'
import { InitCluster } from '@/factory/index'
import InitMenu from '@/factory/index'
import {
  Login,
  logout,
  getUserInfo,
  getMessage,
  getContentByMsgId,
  hasRead,
  removeReaded,
  restoreTrash,
  getUnreadCount
} from '@/api/user'
import { setToken, getToken } from '@/utils/index'
import { _localStorage } from '@/plugins/storage'
const menu = [{
  name: 'enhance',
  path: '/microservice/complat/enhance',
  icon: 'el-icon-edit'
},
{
  name: 'mark',
  path: '/microservice/complat/mark',
  icon: 'el-icon-edit'
}]
const ava = 'https://avatar.saraba1st.com/images/noavatar_small.gif'
export default {
  namespaced: true,
  state: {
    userName: '',
    email: '',
    userId: '',
    clusters: [],
    isAdmin: true,
    userPermissions: {},
    avatarImgPath: '',
    token: getToken(),
    access: '', // 权限信息
    hasGetInfo: false, // 标识是否有用户信息
    unreadCount: 0,
    messageUnreadList: [],
    messageReadedList: [],
    messageTrashList: [],
    messageContentStore: {},
    menu: []
  },
  mutations: {
    setAvatar (state, avatarPath) {
      state.avatarImgPath = avatarPath
    },
    setUserInfo(state, data) {
      _localStorage.user = JSON.stringify(data.user)
      state.email = data.user.email
      state.isAdmin = data.user.is_admin
      state.userPermissions = data.user.user_permissions
      state.userName = data.user.username
      state.hasGetInfo = true
      state.avatarImgPath = ava
      const token = data.token
      state.token = token
      setToken(token)
    },
    setEmail (state, data) {
      state.email = data
    },
    setIsAdmin (state, data) {
      state.isAdmin = data
    },
    setUserPermissions(state, data) {
      state.userPermissions = data
    },
    setUserId (state, id) {
      state.userId = id
    },
    setClusters(state, data) {
      state.clusters = new InitCluster(data)
      _localStorage.clusters = JSON.stringify(state.clusters)
      if (state.clusters.length > 0) {
        _localStorage.cid = state.clusters[0].cluster_id
      }
    },
    setUserName (state, name) {
      state.userName = name
    },
    setAccess (state, access) {
      state.access = access
    },
    setMenu (state, menu) {
      state.menu = new InitMenu(menu)
    },
    setToken (state, token) {
      state.token = token
      setToken(token)
    },
    setHasGetInfo (state, status) {
      state.hasGetInfo = status
    },
    setMessageCount (state, count) {
      state.unreadCount = count
    },
    setMessageUnreadList (state, list) {
      state.messageUnreadList = list
    },
    setMessageReadedList (state, list) {
      state.messageReadedList = list
    },
    setMessageTrashList (state, list) {
      state.messageTrashList = list
    },
    updateMessageContentStore (state, { msg_id, content }) {
      state.messageContentStore[msg_id] = content
    },
    moveMsg (state, { from, to, msg_id }) {
      const index = state[from].findIndex(_ => _.msg_id === msg_id)
      const msgItem = state[from].splice(index, 1)[0]
      msgItem.loading = false
      state[to].unshift(msgItem)
    }
  },
  getters: {
    messageUnreadCount: state => state.messageUnreadList.length,
    messageReadedCount: state => state.messageReadedList.length,
    messageTrashCount: state => state.messageTrashList.length
  },
  actions: {
    // 登录
    handleLogin ({ commit }, { userName, password }) {
      userName = userName.trim()
      return new Promise((resolve, reject) => {
        Login({
          username: userName.trim(),
          password: password
        }).then((res) => {
          // 后面可能会做成动态的，这里我先mock个动态，后面方便改 头像同理
          _localStorage.user = JSON.stringify(res.user)
          commit('setToken', res.token)
          commit('setAvatar', ava)
          commit('setMenu', menu)
          commit('setEmail', res.user.email)
          commit('setIsAdmin', res.user.is_admin)
          commit('setUserPermissions', res.user.user_permissions)
          commit('setUserName', res.user.username)
          commit('setHasGetInfo', true)
          resolve()
        }).catch((err) => {
          reject(err)
        })
      })
    },
    // 获取集群信息
    handleLogOut ({ state, commit }) {
      return new Promise((resolve, reject) => {
        logout(state.token).then(() => {
          commit('setToken', '')
          commit('setAccess', [])
          resolve()
        }).catch((err) => {
          reject(err)
        })
        // 如果你的退出登录无需请求接口，则可以直接使用下面三行代码而无需使用logout调用接口
        // commit('setToken', '')
        // commit('setAccess', [])
        // resolve()
      })
    },
    // 退出登录
    getClusters ({ state, commit }) {
      return new Promise((resolve, reject) => {
        try {
          getClusters().then((res) => {
            commit('setClusters', res.items)
            resolve(res)
          }).catch((err) => {
            commit('setClusters', [])
            resolve(err)
          })
        } catch (error) {
          reject(error)
        }
      })
    },
    // 获取用户相关信息
    getUserInfo ({ state, commit }) {
      return new Promise((resolve, reject) => {
        try {
          getUserInfo(state.token).then((res) => {
            const data = res
            _localStorage.user = JSON.stringify(res)
            commit('setAvatar', ava)
            commit('setUserName', data.username)
            commit('setMenu', menu)
            commit('setEmail', data.email)
            commit('setIsAdmin', data.is_admin)
            commit('setUserPermissions', data.user_permissions)
            commit('setHasGetInfo', true)
            resolve(data)
          }).catch((err) => {
            reject(err)
          })
        } catch (error) {
          reject(error)
        }
      })
    },
    // 此方法用来获取未读消息条数，接口只返回数值，不返回消息列表
    getUnreadMessageCount ({ state, commit }) {
      getUnreadCount().then((res) => {
        const { data } = res
        commit('setMessageCount', data)
      })
    },
    // 获取消息列表，其中包含未读、已读、回收站三个列表
    getMessageList ({ state, commit }) {
      return new Promise((resolve, reject) => {
        getMessage().then((res) => {
          const { unread, readed, trash } = res.data
          commit('setMessageUnreadList', unread.sort((a, b) => new Date(b.create_time) - new Date(a.create_time)))
          commit('setMessageReadedList', readed.map((_) => {
            _.loading = false
            return _
          }).sort((a, b) => new Date(b.create_time) - new Date(a.create_time)))
          commit('setMessageTrashList', trash.map((_) => {
            _.loading = false
            return _
          }).sort((a, b) => new Date(b.create_time) - new Date(a.create_time)))
          resolve()
        }).catch((error) => {
          reject(error)
        })
      })
    },
    // 根据当前点击的消息的id获取内容
    getContentByMsgId ({ state, commit }, { msg_id }) {
      return new Promise((resolve, reject) => {
        const contentItem = state.messageContentStore[msg_id]
        if (contentItem) {
          resolve(contentItem)
        } else {
          getContentByMsgId(msg_id).then((res) => {
            const content = res
            commit('updateMessageContentStore', { msg_id, content })
            resolve(content)
          })
        }
      })
    },
    // 把一个未读消息标记为已读
    hasRead ({ state, commit }, { msg_id }) {
      return new Promise((resolve, reject) => {
        hasRead(msg_id).then(() => {
          commit('moveMsg', {
            from: 'messageUnreadList',
            to: 'messageReadedList',
            msg_id
          })
          commit('setMessageCount', state.unreadCount - 1)
          resolve()
        }).catch((error) => {
          reject(error)
        })
      })
    },
    // 删除一个已读消息到回收站
    removeReaded ({ commit }, { msg_id }) {
      return new Promise((resolve, reject) => {
        removeReaded(msg_id).then(() => {
          commit('moveMsg', {
            from: 'messageReadedList',
            to: 'messageTrashList',
            msg_id
          })
          resolve()
        }).catch((error) => {
          reject(error)
        })
      })
    },
    // 还原一个已删除消息到已读消息
    restoreTrash ({ commit }, { msg_id }) {
      return new Promise((resolve, reject) => {
        restoreTrash(msg_id).then(() => {
          commit('moveMsg', {
            from: 'messageTrashList',
            to: 'messageReadedList',
            msg_id
          })
          resolve()
        }).catch((error) => {
          reject(error)
        })
      })
    }
  }
}
