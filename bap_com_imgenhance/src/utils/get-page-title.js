/*
 * @Description: 页面title
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-11-15 11:15:10
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-04 15:33:55
 */
import { i18n } from '@/plugins/vue-i18n/index'
import defaultSettings from '@/settings'

const title = defaultSettings.title || 'DAP'

export default function getPageTitle(pageTitle) {
  if (pageTitle) {
    return i18n.t(`sidebar.${pageTitle}`) || title
  }
  return `${title}`
}
