/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-03 11:43:35
 * @LastEditors: mayako
 * @LastEditTime: 2021-06-02 17:30:50
 */
// TODO:i18n入口，记得dao-ui改成element i18n具体逻辑参见另一份i18n文档
import Vue from 'vue'
import VueI18n from 'vue-i18n'
import localeD from 'dao-ui/lib/locale'
import i18nEN from '@/i18n-lang/en-US'
import i18nCN from '@/i18n-lang//zh-CN'
import { parseQueryParams } from '@/utils/index'
import { _localStorage } from '../storage'

const $cStorage = _localStorage

Vue.use(VueI18n)
Vue.config.optionMergeStrategies.i18n = (parentVal, childVal) =>
  childVal === undefined ? parentVal : childVal

// 支持的语言类型常量
const LANG = {
  EN: 'en-US',
  ZH: 'zh-CN'
}

/**
 * 是否是支持的语言类型
 * @param {any} lang 语言
 * @returns Boolean
 */
function supportedLang(lang) {
  if (Object.values(LANG).indexOf(lang) === -1) return false
  return true
}

function generateLang() {
  // 1. 使用  url 提供的语言
  const urlLang = parseQueryParams().lang
  if (urlLang) return urlLang
  // 2. 使用 storage 里的语言
  if ($cStorage.lang) return $cStorage.lang
  // 3. 使用浏览器默认语言
  return navigator.language
}

const targetLang = generateLang()
// debugger
// 检测语言是否被支持
let locale = supportedLang(targetLang) ? targetLang : LANG.ZH

// 测试环境中，固定使用中文
if (process.env.NODE_ENV === 'test') {
  locale = LANG.ZH
}
// 使用语言
$cStorage.lang = locale
document.getElementsByTagName('html')[0].setAttribute('lang', locale.split('-')[0])
Vue.config.lang = locale

const i18n = new VueI18n({
  locale,
  messages: {
    [LANG.EN]: i18nEN,
    [LANG.ZH]: i18nCN
  },
  // 回退语言类型，防止错误的语言类型出现
  fallbackLocale: LANG.ZH,
  silentTranslationWarn: true
})
localeD.i18n((key, value) => i18n.t(key, value))

export { i18n, LANG }
