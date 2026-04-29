/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-07 10:44:43
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-10 16:17:20
 */
// packages
import Vue from 'vue';
import Vuex from 'vuex';
import pathify from 'vuex-pathify';

// modules
import router from './modules/router';
import auth from './modules/auth';
import project from './modules/project';
import space from './modules/space';
import style from './modules/style';
import permission from './modules/permission';

// store definition
const store = {
  // state, members, modules, etc
  modules: {
    auth,
    project,
    space,
    router,
    style,
    permission
  },
};

// plugins
const plugins = [
  // https://davestewart.github.io/vuex-pathify/#/setup/install
  // plaese watch
  // https://davestewart.github.io/vuex-pathify/#/discussion/rationale
  // help reduce vuex duplicate code;
  pathify.plugin,
];

// store
Vue.use(Vuex);

export default new Vuex.Store({
  plugins,
  ...store
});
