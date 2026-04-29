/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-11-22 09:29:04
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-07 14:57:52
 */
module.exports = {
  // 模块名
  name: 'batchenhance',
  // 是否是singleSpa
  singleSpa: true,
  noMount: false,
  // 需要分离的模块及对应地址
  importObj: {
    vue: {
      name: 'Vue2',
      url: 'https://cdn.bootcss.com/vue/2.6.10/vue.min.js'
    },
    vuex: {
      name: 'Vuex',
      url: 'https://cdn.bootcss.com/vuex/3.1.0/vuex.min.js'
    },
    'vue-router': {
      name: 'VueRouter',
      url: 'https://cdn.bootcss.com/vue-router/3.5.1/vue-router.min.js'
    }
  }
}
