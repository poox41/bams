/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 17:31:55
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-06 13:37:05
 */
import { get } from 'vuex-pathify';
// import tools from '@/tools';


export default {
  name: 'TenantContainer',

  computed: {
    ...get('auth/*'),
    ...get('space/*'),
    ...get('permission/*'),
    isShowHeader() {
      return !window.__POWERED_BY_QIANKUN__;// eslint-disable-line
    },
  },
  mounted() {
    // console.log(this.error_info, 999);
    console.log('Current Time: ', new Date().toLocaleString());
    // window.addEventListener('resize', tools.Zoom());
  },
  methods: {
    updateMenu() {
      this.$refs.aside.updateMenu();
    }
  }
};
