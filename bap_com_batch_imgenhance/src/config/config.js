/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-08-28 15:31:11
 * @LastEditors: niudandan
 * @LastEditTime: 2021-09-10 14:40:53
 */
// import {
//   validCertName,
//   validGrayVersion,
//   validReplicas,
//   validPort,
//   validClusterID
// } from '@/utils/validate'

export default {
  install: function(Vue, opt) {
    Vue.prototype.extend = function() {
      var length = arguments.length
      var target = arguments[0] || {}
      if (typeof target !== 'object' && typeof target !== 'function') {
        target = {}
      }
      var i = 1
      if (length === 1) {
        target = this
        i--
      }
      for (i; i < length; i++) {
        var source = arguments[i]
        for (var key in source) {
          // 使用for in会遍历数组所有的可枚举属性，包括原型。
          if (Object.prototype.hasOwnProperty.call(source, key)) {
            target[key] = source[key]
          }
        }
      }
      return target
    }
    Vue.prototype.formConfig = {
      smallInputRules: {
        min: 2,
        max: 50,
        message: '限制长度为 2 - 50 个字符'
      },
      bigInputRules: {
        min: 2,
        max: 200,
        message: ''
      },
      tagRules: {
        min: 1,
        max: 10,
        num: 5
      },
      labelWidth: {
        mini: '80px',
        small: '100px',
        medium: '120px',
        max: '140px',
        bigger: '160px',
        biggest: '180px',
        superBiggest: '200px'
      },
      labelPosition: {
        right: 'right',
        left: 'left',
        top: 'top'
      }
    }
    Vue.prototype.loadingConfig = {
      icon: 'el-icon-loading',
      text: '加载中'
    }
  }
}
