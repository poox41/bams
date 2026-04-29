/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 11:36:46
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-06 15:17:43
 */

export default {

  /**
  * @description 配置显示在浏览器标签的title
  */
  title: 'DAP',

  /**
   * @type {boolean} true | false
   * @description Whether show the settings right-panel
   */
  showSettings: true,

  /**
   * @type {boolean} true | false
   * @description Whether need tagsView
   */
  tagsView: true,

  /**
   * @type {boolean} true | false
   * @description Whether fix the header
   */
  fixedHeader: false,

  /**
   * @type {boolean} true | false
   * @description Whether show the logo in sidebar
   */
  sidebarLogo: false,

  /**
   * @type {string | array} 'production' | ['production', 'development']
   * @description Need show err logs component.
   * The default is only used in the production env
   * If you want to also use it in dev, you can pass ['production', 'development']
   */
  errorLog: 'production',

  /**
   * @type {string}
   * loading icon and text
   */
  loadingIcon: 'el-icon-loading',
  loadingText: '加载数据中',

  /**
  * @description token在Cookie中存储的天数，默认1天
  */
  cookieExpires: 1,

  /**
  * @description 是否使用国际化，默认为false
  *              如果不使用，则需要在路由中给需要在菜单中展示的路由设置meta: {title: 'xxx'}
  *              用来在菜单中显示文字
  */
  useI18n: true,

  /**
  * @description api请求基础路径
  */
  baseUrl: {
    dev: 'https://www.easy-mock.com/mock/5add9213ce4d0e69998a6f51/iview-admin/',
    pro: 'https://produce.com'
  },

  /**
  * @description 默认打开的首页的路由name值，默认为mc
  */
  homeName: 'enhance',

  /**
  * @description 需要加载的插件
  */
  plugin: {
    'error-store': {
      showInHeader: true, // 设为false后不会在顶部显示错误日志徽标
      developmentOff: true // 设为true后在开发环境不会收集错误信息，方便开发中排查错误
    }
  }
}
