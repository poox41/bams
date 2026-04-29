/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-04-15 14:35:33
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-15 14:35:34
 */
module.exports = {
  title: '质量缺陷识别平台',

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
  loadingText: '加载数据中'
};
