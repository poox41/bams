export default {
  healthCheck: '存活检查',
  healthCheckDesc: '检查容器是否正常，不正常则重启容器',
  readyCheck: '就绪检查',
  readyCheckDesc: '检查容器是否就绪，不就绪则停止转发流量到当前容器',
  postStartOp: '容器启动后操作',
  postStartOpDesc: '容器启动后，会立即执行该操作。如果该操作执行失败，则容器被中止，并根据重启策略判断是否重启',
  preStopOp: '容器停止前操作',
  preStopOpDesc: '容器停止前，会立即执行该操作。当该操作执行完毕后，无论操作成功或失败，容器都会被停止',
  none: '无',
  execCmd: '执行命令',
  httpGet: '发送网络 GET 请求',
  tcpSocket: '测试 TCP Socket 连接'
}
