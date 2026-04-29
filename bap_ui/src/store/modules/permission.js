/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-10 16:15:18
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-28 14:51:50
 */
import { make } from 'vuex-pathify';
import StorageService from '@/services/storage.service';

const state = {
  permission: StorageService.getPermission() || {},
  error_info: StorageService.getErrorInfo(),
};

// make all mutations
const mutations = make.mutations(state);

// automatically create  action
const actions = {
  ...make.actions('permission'),
  ...make.actions('error_info'),
};

export default {
  namespaced: true,
  state,
  mutations,
  actions,
};
