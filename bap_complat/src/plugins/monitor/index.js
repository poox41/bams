/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-03 11:43:35
 * @LastEditors: mayako
 * @LastEditTime: 2021-06-02 17:22:57
 */
import { moment, momentDetail } from '../moment'

export default function install(Vue) {
  const { host } = window.location
  // 给本地开发环境更多直观的 runtime 报错信息，便于快速定位问题
  // 只需要覆盖本地即可，打包出来的环境交给 sentry 管理
  // TODO: 错误上报和归档 这块你们可以不用管

  const isLocalDevelopment =
    process.env.NODE_ENV === 'development' &&
    (host.includes('localhost') || host.includes('127.0.0.1'))

  if (isLocalDevelopment) {
    const noty = (msg) => {
      Notification.requestPermission((status) => {
        if (status === 'granted') {
          const n = new Notification('DaoCloud', {
            tag: `${momentDetail()}+${Math.random().toString()}`,
            body: msg,
            requireInteraction: true
          })
          // 点击后进入对应 URL 且立即关闭
          n.onclick = () => {
            window.open(window.location.href)
            n.close()
          }
          // 15 秒后自动关闭
          setTimeout(() => {
            n.close()
          }, 15000)
        } else {
          console.warn('Notification disabled ?')
        }
      })
    }

    Vue.config.errorHandler = (err, vm, info) => {
      const t = `Runtime 错误 - ${moment().format('HH:mm:ss')}`
      noty(t)
      console.group(`%c ${t}`, 'background:#F14836;color:#3D444F')
      console.error(err)
      // `info` 是 Vue 特定的错误信息，比如错误所在的生命周期钩子
      console.error(info)
      console.log(vm)
      console.groupEnd()
    }

    Vue.config.warnHandler = (msg, vm, trace) => {
      const t = `Runtime 告警 - ${moment().format('HH:mm:ss')}`
      noty(t)
      console.group(`%c ${t}`, 'background:#F7B32B;color:#3D444F')
      console.error(msg)
      // `trace` 是组件的继承关系追踪
      console.error(trace)
      console.log(vm)
      console.groupEnd()
    }
  }
}
