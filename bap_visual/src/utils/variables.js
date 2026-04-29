/*
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2021-06-30 16:58:10
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-07-01 14:58:02
 */
// 服务治理-策略内容列表
const HTTP_STRATEGY_LIST = [
  {
    value: 'ROUND_ROBIN',
    name: '轮询'
  },
  {
    value: 'LEAST_CONN',
    name: '最小连接数'
  },
  {
    value: 'RANDOM',
    name: '随机'
  }, {
    value: 'SESSION_HOLD',
    name: '会话保持'
  }
]
const TCP_STRATEGY_LIST = [
  {
    value: 'ROUND_ROBIN',
    name: '轮询'
  },
  {
    value: 'LEAST_CONN',
    name: '最小连接数'
  },
  {
    value: 'RANDOM',
    name: '随机'
  }
]
// 会话保持
const SESSION_HOLD_LIST = [
  {
    value: 'http_header_name',
    name: '基于 HTTP 头'
  },
  {
    value: 'http_cookie_name',
    name: '基于 Cookie 键'
  },
  {
    value: 'use_source_ip',
    name: '基于 SourceIP'
  }
]
export {
  HTTP_STRATEGY_LIST,
  TCP_STRATEGY_LIST,
  SESSION_HOLD_LIST
}
