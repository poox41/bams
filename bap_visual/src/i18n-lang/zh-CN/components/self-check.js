export default {
  checkSummary: '截至 {datetime}，运行了 {total} 个可靠性测试，{success} 成功，{critical} 严重，{warning} 警告，{info} 信息，{failed} 失败，{running} 检查中，{timeout} 超时',
  checkFailed: '检查失败',
  number: '异常编号',
  description: '描述',
  deployment: '服务',
  influences: '影响',
  possibleReason: '可能的原因',
  solution: '解决方案',
  checking: '检查中',
  checkAgain: '重新检查',
  didNotCheckAnyItems: '没有检查任何项目',
  severity: '严重程度',
  Service: '负载均衡',
  noException: '一切正常',
  checkTimeout: '检查超时',
  app: {
    dialogTitle: '应用 {app} 可靠性检查（技术预览）',
    selfCheckFailedBecause: '应用自检失败，原因:{reason}'
  },
  system: {
    dialogTitle: '平台可靠性检查（技术预览）',
    selfCheckFailedBecause: '平台自检失败，原因:{reason}'
  }
}
