/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-03 11:59:26
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-04-15 11:03:12
 */
/*
 * @Description: i18n中文资源
 * @Author: pengfei.xu
 * */
import app from './app'

import common from './common'
import components from './components'
import validation from './validation'
import zhLocale from 'dao-ui-p/lib/locale/lang/zh-CN'

export default {
  ...app,
  common,
  com: components,
  validation,
  ...zhLocale
}
