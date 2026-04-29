/*
 * @Author: zj.wang
 * @Date: 2019-09-03 17:49:51
 * @LastEditors: gezuxia
 * @LastEditTime: 2019-12-05 14:00:34
 * @Description:
 */

/** 应用名称
  * 英文、数字、-组合，且只能数字/英文开头，首尾不能空格，中国中间可空格
  */
export function isAppName(data) {
  return /^([a-zA-Z0-9])+(\s?[a-zA-Z0-9\-]+)*$/.test(data)
}

/** 通常名称
 * 首尾不能空格，中间可空格
 */
export function isName(data) {
  return /^([\S\u4e00-\u9fa5])+(\s?[\S\u4e00-\u9fa5]+)*$/.test(data)
}

/** 角色名称
 * 中英文、数字组合，且只能中英文开头
 */
// \s 任何空白字符 \S:非空白字符
export function isNormalName(data) {
  // return /^([\S\u4e00-\u9fa5])+(\s?[\S\u4e00-\u9fa5]+)*$/.test(data)
  return /^([a-zA-Z\u4e00-\u9fa5])+(\s*[a-zA-Z0-9\u4e00-\u9fa5]+)*$/.test(data)
}

/** 路由
 * @param {string} path
 * @returns {Boolean}
 */
export function isExternal(path) {
  return /^(https?:|mailto:|tel:)/.test(path)
}

/**
 * @param {string} str
 * @returns {Boolean}
 */
export function validUsername(str) {
  const valid_map = ['admin', 'editor']
  return valid_map.indexOf(str.trim()) >= 0
}

/**
 * @param {string} url
 * @returns {Boolean}
 */
export function validURL(url) {
  const reg = /^(https?|ftp):\/\/([a-zA-Z0-9.-]+(:[a-zA-Z0-9.&%$-]+)*@)*((25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]?)(\.(25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])){3}|([a-zA-Z0-9-]+\.)*[a-zA-Z0-9-]+\.(com|edu|gov|int|mil|net|org|biz|arpa|info|name|pro|aero|coop|museum|[a-zA-Z]{2}))(:[0-9]+)*(\/($|[a-zA-Z0-9.,?'\\+&%$#=~_-]+))*$/
  return reg.test(url)
}

/**
 * @param {string} str
 * @returns {Boolean}
 */
export function validLowerCase(str) {
  const reg = /^[a-z]+$/
  return reg.test(str)
}

/**
 * @param {string} str
 * @returns {Boolean}
 */
export function validUpperCase(str) {
  const reg = /^[A-Z]+$/
  return reg.test(str)
}

/**
 * @param {string} str
 * @returns {Boolean}
 */
export function validAlphabets(str) {
  const reg = /^[A-Za-z]+$/
  return reg.test(str)
}

/**
 * @param {string} email
 * @returns {Boolean}
 */
export function validEmail(email) {
  const reg = /^(([^<>()\[\]\\.,;:\s@"]+(\.[^<>()\[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/
  return reg.test(email)
}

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

/** 验证字符是否全都为空格
 * @param {String} str
 */
export function isAllEmpty(str) {
  if (str && str.length > 0 && str.split(' ').join('').length === 0) {
    return false
  }
  return true
}
