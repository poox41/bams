/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2021-11-11 14:27:14
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-12 17:46:57
 */
import Vue from 'vue';
import './public-path';
import Viser from 'viser-vue';
import echarts from 'echarts'; /* eslint-disable */
import unregister from './permission'
import ElementUI from 'element-ui';
import App from './App.vue';
import router from './router';
import store from './store/index';
import Components from './view/components';
// external reference
import 'element-ui/lib/theme-chalk/index.css';
// user-defined
import tools from './tools';
import Filters from './view/filters';
import Directives from './directives/index'
import './styles/index.scss';
import './assets/svgs/index';
import { codemirror } from 'vue-codemirror'
import 'codemirror/lib/codemirror.css'
import './styles/element-variables.scss'

// 子应用模式
let instance = null
let routerA = null
let routerEvent = {}

export async function bootstrap() {
  console.log('vue app bootstraped')
}
export async function mount(props) {
  console.log('props from main framework', props)
  Vue._installedPlugins = []
  Vue.prototype.qiankun = window.__POWERED_BY_QIANKUN__
  Vue.config.productionTip = false
  Vue.prototype.instance = instance
  Vue.use(codemirror)

  Vue.prototype.$date = tools.newDate;
  Vue.prototype.$echarts = echarts;

  Vue.use(ElementUI);
  Vue.use(Viser);
  Vue.use(Components);
  Vue.use(Filters);
  Vue.use(Directives);
  if (window.__POWERED_BY_QIANKUN__) {
    routerA = router(props.name)
  } else {
    routerA = router()
  }
  routerEvent = unregister(routerA)
  instance = new Vue({
    router: routerA,
    store,
    render: h => h(App)
  }).$mount('#app')
}

export async function unmount() {
  instance.$destroy()
  if (window.wex) {
    window.wex.off('lang')
    window.wex.off('spaceSelect')
    window.wex.off('userViewChange')
  }
  instance.$el.innerHTML = ''
  routerEvent()
  instance = null
  routerA = null
  window.routerTT = null
  store.dispatch('permission/setError_info', '');
  // 清除所有计时器
  let end = setInterval(function () { }, 10000);
  for (let i = 1; i <= end; i++) {
    clearInterval(i);
  }
}
