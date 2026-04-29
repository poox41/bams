/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-08-28 15:31:11
 * @LastEditors: mayako
 * @LastEditTime: 2020-03-10 15:49:56
 */

export default {
  install: function(Vue, opt) {
    Vue.prototype.formConfig = {
      smallInputRules: {
        min: 1,
        max: 30,
        message: '长度在 1 到 30 个字符'
      },
      bigInputRules: {
        min: 1,
        max: 200,
        message: '长度在 1 到 200 个字符'
      },
      tagRules: {
        min: 1,
        max: 10,
        num: 5
      }
    }
    Vue.prototype.loadingConfig = {
      loadingIcon: 'el-icon-loading',
      loadingText: '加载数据中'
    }
  }
}
