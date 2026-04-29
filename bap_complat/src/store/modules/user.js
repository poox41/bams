/*
 * @Description: 用户主题以及用户信息
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-04 14:07:12
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-19 17:30:26
 */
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
    userInfo: {},
    toolsList: [],
    activeBtn: '',
    taskName: ''
  },
  mutations: {
    setAutoStyle(state, autoStyle) {
      state.autoStyle = autoStyle
    },
    setUserInfo(state, userInfo) {
      state.userInfo = userInfo
    },
    setToolsList(state, toolsList) {
      state.toolsList = toolsList
    },
    setActiveBtn(state, activeBtn) {
      state.activeBtn = activeBtn
    },
    setTaskName(state, taskName) {
      state.taskName = taskName
    }
  },
  getters: {
    autoStyle: state => state.autoStyle,
    token: state => state.userInfo.token,
    username: state => state.userInfo.username,
    toolsList: state => state.toolsList,
    activeBtn: state => state.activeBtn,
    taskName: state => state.taskName
  },
  actions: {

  }
}
