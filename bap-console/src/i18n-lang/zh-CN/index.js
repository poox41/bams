/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-03 11:59:26
 * @LastEditors: mayako
 * @LastEditTime: 2020-03-10 16:10:05
 */
/*
 * @Description: i18n中文资源
 * @Author: pengfei.xu
 * */
import app from './app'

import common from './common'
import zhLocale from 'dao-ui/lib/locale/lang/zh-CN'
export default {
  ...app,
  common,
  ...zhLocale
}
