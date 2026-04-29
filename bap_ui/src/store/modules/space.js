/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-12-27 10:05:44
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-22 10:39:19
 */
import { make } from 'vuex-pathify';
import StorageService from '@/services/storage.service';

const state = {
  spaces: StorageService.getSpaces() || [],
  space: StorageService.getSpace() || {},
  tenant: StorageService.getTenant() || {},
  isUserViewer: true // 是否为租户视图
};

// make all mutations
const mutations = make.mutations(state);

// automatically create  action
const actions = {
  ...make.actions('spaces'),
  ...make.actions('space'),
  ...make.actions('tenant'),
};

export default {
  namespaced: true,
  state,
  mutations,
  actions,
};
