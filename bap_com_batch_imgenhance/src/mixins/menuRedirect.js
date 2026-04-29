/*
 * @Description: 用于页面跳转后同步dce菜单
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-07-08 16:18:54
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-07-08 16:25:45
 */
import queryString from 'query-string'
export default {
  methods: {
    // fix: dce菜单未跟随跳转的问题
    sideMenuActiveReset(path) {
      const env_header = this.$storage.env_header
      if (env_header === 'none') {
        // 解决其他页面跳转至指标监控页但是菜单未跳转的情况
        if (window.parent === window) {
          return
        }
        // platform is in DCE
        const platform = window.parent.window
        if (!platform) {
          console.log('window.parent.window is empty')
          return
        }
        const { hash } = platform.location
        // DCE address will like http://10.31.51.1/index.html?tenant=default#/plugin/iframe?url=http%3A%2F%2F10.31.51.1%2Fdce%2Fproxy%2Fclusters%2F4234C70F-1223-ADAF-2500-7CB3EDAA2E64%2Fplugin%2F29000%2Fui%2F%23%2F%3Fredirect%3D%2Fmonitoring-center%2Fmonitor&hideStatusBar=false&tenantDependent=false
        const pluginURL = hash.slice(1)
        const pURL = queryString.parseUrl(pluginURL)
        // query.url is above $PLUGIN_SELF_URL
        const insightURL = pURL.query.url
        // redirectUrl
        const redirectUrl = insightURL.toString().split('?')
        const newRedirectUrl = redirectUrl[0] + `?redirect=${path}`
        // hashQuery 将url拼在首位
        let hashQuery = `url=${encodeURIComponent(newRedirectUrl)}`
        Object.keys(pURL.query).forEach((item) => {
          if (item !== 'url') {
            hashQuery += `&${item}=${pURL.query[item]}`
          }
        })
        platform.location.hash = `#${pURL.url}?${hashQuery}`
      }
    }
  }
}
