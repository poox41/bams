/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-03 11:59:26
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-04-15 11:03:01
 */
import app from './app'

import common from './common'
import components from './components'
import validation from './validation'
import enLocale from 'dao-ui-p/lib/locale/lang/en'

export default {
  ...app,
  common,
  com: components,
  validation,
  ...enLocale
}
