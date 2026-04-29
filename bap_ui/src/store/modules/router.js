/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-15 11:29:45
 * @LastEditors: liyumeng
 * @LastEditTime: 2021-12-22 15:20:58
 */
import { make } from 'vuex-pathify';
import StorageService from '@/services/storage.service';

const state = {
  activeName: '',
  breadcrumbList: StorageService.getBread() || [],
};

// make all mutations
const mutations = make.mutations(state);

// automatically create  action
const actions = {
  ...make.actions('activeName'),
  ...make.actions('breadcrumbList'),
};

export default {
  namespaced: true,
  state,
  mutations,
  actions,
};
