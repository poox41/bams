/**
 * PREFIX 填写子应用前缀
 */
const PREFIX = '' // 主应用
const PPREFIX = 'DAP_' // 子应用-dap
function formatKey(key) {
  return (PREFIX + key).toUpperCase()
}

/**
  * AUTH
  */

const LANG = PREFIX + 'LANG'
const AUTH_TOKEN = 'AUTH_TOKEN'
const REFRESH_TOKEN = 'REFRESH_TOKEN'
const OAUTH_TYPE = 'OAUTH_TYPE'
const PERMISSION = 'PERMISSION'
const SPACES = 'SPACES'
const USERINFO = 'USERINFO'
const SPACE = 'SPACE'
const TENANT = 'TENANT'
const KEYCLOAKCODE = 'KEYCLOAKCODE'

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
    return localStorage.getItem(AUTH_TOKEN)
  },
  set auth_token(token) {
    localStorage.setItem(AUTH_TOKEN, token)
  },
  // oauth_type
  get oauth_type() {
    return localStorage.getItem(OAUTH_TYPE)
  },
  set oauth_type(type) {
    localStorage.setItem(OAUTH_TYPE, type)
  },
  // oauth_type
  get refresh_token() {
    return localStorage.getItem(REFRESH_TOKEN)
  },
  set refresh_token(token) {
    localStorage.setItem(REFRESH_TOKEN, token)
  },
  // userName
  get userInfo() {
    return JSON.parse(localStorage.getItem(USERINFO))
  },
  set userInfo(n) {
    localStorage.setItem(USERINFO, JSON.stringify(n))
  },
  // permission
  get permission() {
    return JSON.parse(localStorage.getItem(PERMISSION))
  },
  set permission(n) {
    localStorage.setItem(PERMISSION, JSON.stringify(n))
  },
  // spaces
  get spaces() {
    return JSON.parse(localStorage.getItem(SPACES))
  },
  set spaces(n) {
    localStorage.setItem(SPACES, JSON.stringify(n))
  },
  // space
  get space() {
    return JSON.parse(localStorage.getItem(SPACE))
  },
  set space(n) {
    localStorage.setItem(SPACE, JSON.stringify(n))
  },
  // spaces
  get tenant() {
    return JSON.parse(localStorage.getItem(TENANT))
  },
  set tenant(n) {
    localStorage.setItem(TENANT, JSON.stringify(n))
  },

  set keycloakcode(n) {
    localStorage.setItem(KEYCLOAKCODE, JSON.stringify(n))
  },
  get keycloakcode() {
    return JSON.parse(localStorage.getItem(KEYCLOAKCODE))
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
  },


}

export default function install(Vue) {
  Vue.prototype.$storage = _localStorage
}
export { PREFIX, PPREFIX }

