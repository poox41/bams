/*
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2021-03-02 16:19:12
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-04-15 16:18:09
 */
import { Message } from 'dao-ui-p'
import { i18n } from '@/plugins'
// 默认： 删除成功
export function messageInfo(message = i18n.t('common.deletedSuccessfully'), type = 'success') {
  return Message({
    message: message,
    type: type
  })
}
