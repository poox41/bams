/*
 * @Description: 自定义动态主题色
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-12-08 10:14:31
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-16 13:55:56
 */
import { make } from 'vuex-pathify';
// import StorageService from '@/services/storage.service';

const state = {
  autoStyle: {
    platform_name: '',
    header_color: '#141416',
    left_color: '#282828',
    left_color_hover: '#08CA8E',
    show_child_system: true,
  },
};

// make all mutations
const mutations = make.mutations(state);

// automatically create  action
const actions = {
  // ...make.actions('spaces'),
};

export default {
  namespaced: true,
  state,
  mutations,
  actions,
};
