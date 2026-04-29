/*
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2019-11-04 15:28:46
 * @LastEditors: gezuxia
 * @LastEditTime: 2019-11-08 16:13:32
 */
/**
 * 审核任务状态
 * 0:待审批; 1:已同意; 2:已拒绝; 3:待提交
*/

export const REVIEW_STATUS_TAG_TYPE = {
  WAIT_REVIEW: 0, // 待审核
  PASSED: 1, // 已通过
  REJECTED: 2, // 已拒绝
  WAIT_SUBMIT: 3 // 待提交
}

// 根据任务状态 定义tag的类型
export function getReviewTagType(status) {
  var data = new Map([
    [REVIEW_STATUS_TAG_TYPE.WAIT_REVIEW, ['']],
    [REVIEW_STATUS_TAG_TYPE.PASSED, ['success']],
    [REVIEW_STATUS_TAG_TYPE.REJECTED, ['danger']],
    [REVIEW_STATUS_TAG_TYPE.WAIT_SUBMIT, ['info']],
    ['default', ['未知']]
  ])
  return data.get(status) ? data.get(status)[0] : data.get('default')[0]
}

// 根据任务状态的字段定义，来格式化状态为中文显示
export function getReviewStatus(status) {
  var data = new Map([
    [REVIEW_STATUS_TAG_TYPE.WAIT_REVIEW, ['待审核']],
    [REVIEW_STATUS_TAG_TYPE.PASSED, ['已通过']],
    [REVIEW_STATUS_TAG_TYPE.REJECTED, ['未通过']],
    [REVIEW_STATUS_TAG_TYPE.WAIT_SUBMIT, ['待提交']],
    ['default', ['未知']]
  ])
  return data.get(status) ? data.get(status)[0] : data.get('default')[0]
}
