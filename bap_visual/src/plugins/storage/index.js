/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-01-12 16:56:17
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-20 15:04:37
 */
/**
 * PREFIX 填写子应用前缀
 */
const PREFIX = 'MESHM_'
const PPREFIX = 'MESH_'
function formatKey(key) {
  return (PREFIX + key).toUpperCase()
}

/**
 * AUTH
 */
const USER_NAME = formatKey('username')
const LANG = PPREFIX + 'LANG'
const AUTH_TOKEN = 'USER'
const SPACE_ID = 'SPACE_ID'
const ANNOTATION_ID = 'ANNOTATION_ID'
const CURRENT_INDEX = 'CURRENT_INDEX'
const FILE_ID = 'FILE_ID'
const FILE = 'FILE'
const TASK_TYPE = 'TASK_TYPE'
const ORIGIN = 'ORIGIN'
const ALGORITHM_ID = 'ALGORITHM_ID'
const MANAGE = 'MANAGE'

/**
 * AppPlatform
 * 记住上次选择的平台和版本
 */
const AppPlatform = formatKey('AppPlatform')
// cache

export const _localStorage = {
  get lang() {
    // 默认语言：中文简体
    return localStorage.getItem(LANG)
  },

  set lang(lang) {
    localStorage.setItem(LANG, lang)
  },
  // auth_token
  get auth_token() {
    return JSON.parse(localStorage.getItem(AUTH_TOKEN)).token
  },
  set auth_token(token) {
    localStorage.setItem(AUTH_TOKEN, token)
  },
  // space_id
  get space_id() {
    return localStorage.getItem(SPACE_ID)
  },
  // annotation_id
  get annotation_id() {
    return localStorage.getItem(ANNOTATION_ID)
  },
  // algorithm_id
  get algorithm_id() {
    return localStorage.getItem(ALGORITHM_ID)
  },
  // manage
  get manage() {
    return JSON.parse(localStorage.getItem(MANAGE))
  },
  // file_id
  get file_id() {
    return localStorage.getItem(FILE_ID)
  },
  // file_id
  set file_id(id) {
    return localStorage.setItem(FILE_ID, id)
  },
  // file
  get file() {
    return JSON.parse(localStorage.getItem(FILE))
  },
  // file
  set file(r) {
    localStorage.setItem(FILE, JSON.stringify(r))
  },
  // taskType
  get task_type() {
    return localStorage.getItem(TASK_TYPE)
  },
  get origin() {
    return localStorage.getItem(ORIGIN)
  },
  // currentIndex
  get currentIndex() {
    return localStorage.getItem(CURRENT_INDEX)
  },
  // userName
  get userName() {
    return JSON.parse(localStorage.getItem(AUTH_TOKEN)).username
  },
  set userName(n) {
    localStorage.setItem(USER_NAME, n)
  },
  // 上一次选择的运行环境
  get appPlatform() {
    return JSON.parse(localStorage.getItem(AppPlatform))
  },
  set appPlatform(p) {
    localStorage.setItem(AppPlatform, JSON.stringify(p))
  },
  clear: () => {
    // 只保留语言
    const lang = localStorage.getItem(LANG)
    localStorage.clear()
    if (lang) {
      localStorage.setItem(LANG, lang)
    }
  },

  getItem(key) {
    return localStorage.getItem(formatKey(key))
  },

  setItem(key, val) {
    return localStorage.setItem(formatKey(key), val)
  },
  removeItem(key) {
    return localStorage.removeItem(formatKey(key))
  }
}

export default function install(Vue) {
  Vue.prototype.$storage = _localStorage
}
export { PREFIX, PPREFIX }
