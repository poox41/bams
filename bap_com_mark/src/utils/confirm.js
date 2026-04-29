/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-13 11:42:08
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-05-14 15:29:11
 */
import { MessageBox } from 'dao-ui-p'

/**
 * @param {String} isDelete 是否为删除确认框，默认为普通确认框（用于删除和普通确认框的【确认】按钮样式）
 * @param {String} title 确认框标题
 * @param {String} message 确认框提示内容
 * @param {String} type 确认框类型
 */
export function handleConfirm(isDelete = '', title = '提示', message = '确定执行此操作吗？', type = '') {
  return MessageBox.confirm(message, {
    title: title,
    type: type,
    confirmButtonText: '确认',
    confirmButtonType: 'warning',
    cancelButtonText: '取消',
    cancelButtonClass: 'is-plain',
    confirmButtonClass: !isDelete ? '' : 'el-button--danger'
    // center: true
  })
}
