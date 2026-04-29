/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-11-22 09:29:04
 * @LastEditors: lym
 * @LastEditTime: 2024-04-02 11:22:25
 */
module.exports = {
  // 需要分离的模块及对应地址
  importObj: {
    vue: {
      name: 'VueF',
      url: '/microservice/complat/mod/vue.min.js',
      alias: 'Vue2',
      fakeurl: '/microservice/complat/mod/vue2.min.js'
    },
    vuex: {
      name: 'Vuex',
      url: '/microservice/complat/mod/vuex.min.js'
    },
    'vue-router': {
      name: 'VueRouter',
      url: '/microservice/complat/mod/vue-router.min.js'
    }
  }
}
