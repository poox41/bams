/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-11-22 09:29:04
 * @LastEditors: mayako
 * @LastEditTime: 2021-09-14 16:12:25
 */
module.exports = {
  // 需要分离的模块及对应地址
  importObj: {
    vue: {
      name: 'VueF',
      url: '/mod/vue.min.js',
      alias: 'Vue2',
      fakeurl: '/mod/vue2.min.js'
    },
    vuex: {
      name: 'Vuex',
      url: '/mod/vuex.min.js'
    },
    'vue-router': {
      name: 'VueRouter',
      url: '/mod/vue-router.min.js'
    }
  }
}
