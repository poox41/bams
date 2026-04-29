/*
 * @Author: zj.wang
 * @Date: 2019-08-29 17:57:14
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-17 14:27:28
 * @Description:
 */
// import parseTime, formatTime and set to filter
export { parseTime, formatTime, cutFirstNameToAvatar } from '@/utils'

/**
 * Show plural label if time is plural number
 * @param {number} time
 * @param {string} label
 * @return {string}
 */
function pluralize(time, label) {
  if (time === 1) {
    return time + label
  }
  return time + label + 's'
}

/**
 * @param {number} time
 */
export function timeAgo(time) {
  const between = Date.now() / 1000 - Number(time)
  if (between < 3600) {
    return pluralize(~~(between / 60), ' minute')
  } else if (between < 86400) {
    return pluralize(~~(between / 3600), ' hour')
  } else {
    return pluralize(~~(between / 86400), ' day')
  }
}

/**
 * Number formatting
 * like 10000 => 10k
 * @param {number} num
 * @param {number} digits
 */
export function numberFormatter(num, digits) {
  const si = [
    { value: 1E18, symbol: 'E' },
    { value: 1E15, symbol: 'P' },
    { value: 1E12, symbol: 'T' },
    { value: 1E9, symbol: 'G' },
    { value: 1E6, symbol: 'M' },
    { value: 1E3, symbol: 'k' }
  ]
  for (let i = 0; i < si.length; i++) {
    if (num >= si[i].value) {
      return (num / si[i].value + 0.1).toFixed(digits).replace(/\.0+$|(\.[0-9]*[1-9])0+$/, '$1') + si[i].symbol
    }
  }
  return num.toString()
}

/**
 * 10000 => "10,000"
 * @param {number} num
 */
export function toThousandFilter(num) {
  return (+num || 0).toString().replace(/^-?\d+/g, m => m.replace(/(?=(?!\b)(\d{3})+$)/g, ','))
}

/**
 * Upper case first char
 * @param {String} string
 */
export function uppercaseFirst(string) {
  return string.charAt(0).toUpperCase() + string.slice(1)
}

/**
 * 字符太长显示省略号
 */
export function ellipsisString(value, length) {
  if (!value) return ''
  const len = Number(length) || 10
  if (value.length > len) {
    return value.slice(0, len) + '...'
  }
  return value
}
export function statusFilter(value) {
  const type = {
    READY: '等待创建',
    WAITING: '任务排队中',
    PENDING: '调度失败',
    CREATING: '任务创建中',
    RUNNING: '任务运行中',
    STOP: '任务终止',
    CANCEL: '排队取消',
    SUCCESS: '任务完成',
    FAILED: '任务失败',
    DELETED: '任务已删除'
  }
  return type[value] || '-'
}
