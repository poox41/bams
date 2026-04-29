/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 1985-10-26 16:15:00
 * @LastEditors: mayako
 * @LastEditTime: 2021-06-02 17:24:07
 */
import Noty from 'noty'
import 'noty/lib/noty.css'
import 'animate.css'

Noty.overrideDefaults({
  layout: 'topCenter',
  theme: 'relax',
  type: 'success',
  progressBar: false,
  timeout: 3000,
  closeWith: ['click', 'button'],
  animation: {
    open: 'animated fadeInDown',
    close: 'animated fadeOutUp'
  }
  // killer: true, // 关掉其它 noty
})

const $noty = {
  show(text, type, layout, theme, timeout) {
    return new Noty({ text, type, layout, theme, timeout }).show()
  },
  success(text) {
    this.show(text, 'success', 'topCenter', 'relax', 1000)
  },
  warning(text) {
    this.show(text, 'warning', 'topCenter', 'relax', 1000)
  },
  error(text) {
    this.show(text, 'error', 'topCenter', 'relax', 5000) // error 的 noty 显示时间长些
  }
}

window.Noty = Noty
window.$noty = $noty

export default function install(Vue) {
  Vue.prototype.$noty = $noty
}

export { Noty, $noty }
