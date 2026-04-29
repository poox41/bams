import _ from 'lodash'

window._ = _

export default function install(Vue) {
  Vue.prototype.$_ = _
}
