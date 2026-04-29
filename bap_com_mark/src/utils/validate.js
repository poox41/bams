/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-08-24 17:23:13
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-07 16:00:32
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
