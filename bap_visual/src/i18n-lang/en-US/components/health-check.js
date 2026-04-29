export default {
  healthCheck: 'health check',
  healthCheckDesc: 'check whether container is healthy and restart container if not healthy',
  readyCheck: 'ready check',
  readyCheckDesc: 'check whether container is ready and stop forwarding  traffic to this container if not ready',
  postStartOp: 'post-start hook',
  postStartOpDesc: 'execute this command after container start. If this command failed then terminate this container and execute restart policy',
  preStopOp: 'pre-stop hook',
  preStopOpDesc: 'execute this command before container stop. Container will be stopped whether this command succeed or not.',
  none: 'none',
  execCmd: 'execute command',
  httpGet: 'Send GET request',
  tcpSocket: 'Test TCP Socket connection'
}
