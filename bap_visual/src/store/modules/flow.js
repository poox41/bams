/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-02-17 14:27:11
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-19 15:24:59
 */

const state = {
  statusList: [],
  components_list: 0,
  canvasInfo: {},
  run_status: ''
}

const mutations = {
  add_index (state, data) {
    console.log('zzzz')
    state.components_list = state.components_list + 1
  },
  setCanvasInfo(state, data) {
    state.canvasInfo = data
  },
  setRunStatus(state, data) {
    state.run_status = data
  }
}

const actions = {

}

export default {
  namespaced: true,
  state,
  mutations,
  actions
}
