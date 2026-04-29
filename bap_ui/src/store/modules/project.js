import { make } from 'vuex-pathify';

const state = {
    project: {},
};

// make all mutations
const mutations = make.mutations(state);

// automatically create  action
const actions = {
  ...make.actions('project'),
};

export default {
  namespaced: true,
  state,
  mutations,
  actions,
};
