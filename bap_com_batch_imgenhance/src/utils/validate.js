/*
 * @Author: zj.wang
 * @Date: 2019-09-03 17:49:51
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-07 15:59:49
 * @Description:
 */

/**
 * @param {string} str
 * @returns {Boolean}
 */
export function isString(str) {
  if (typeof str === 'string' || str instanceof String) {
    return true
  }
  return false
}

/**
 * @param {Array} arg
 * @returns {Boolean}
 */
export function isArray(arg) {
  if (typeof Array.isArray === 'undefined') {
    return Object.prototype.toString.call(arg) === '[object Array]'
  }
  return Array.isArray(arg)
}

