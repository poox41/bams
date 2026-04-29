/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-21 10:33:09
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-09 18:21:32
 */
import { get } from 'vuex-pathify';

export default {
  name: 'Welcome',
  data() {
    return {
      userInfo: {},
      info: [{
        name: 'noTenant',
        text: '未绑定租户',
        tips: '您当前账户尚未绑定租户，请联系管理员绑定租户后重新登录',
        icon: 'icon-yonghujinyongbeifen',
        btn: true
      }, {
        name: 'noSpace',
        text: '未绑定项目组',
        tips: '您当前帐户尚未绑定项目，请联系管理员绑定项目组后重新登录',
        icon: 'icon-xiangmuzu',
        btn: true
      }, {
        name: 'noMenu',
        text: '无菜单权限',
        tips: '您暂无菜单使用权限，请联系管理员更改设置',
        icon: 'icon-quanxian',
      }, {
        name: 'disable',
        text: '角色状态禁用中',
        tips: '您的账户角色状态已被禁用，请联系管理员更改设置',
        icon: 'icon-yonghujinyong',
      }]
    };
  },
  computed: {
    ...get('permission/*'),
    currentInfo() {
      return this.info.find(i => i.name === this.error_info);
    }
  },
  mounted() {
    this.userInfo = JSON.parse(window.localStorage.getItem('USER_INFO'));
    // if (status === false) {
    //   this.$message({
    //     showClose: true,
    //     message: '该用户角色状态禁用中',
    //     type: 'error',
    //   });
    // } else if (status === undefined) {
    //   this.$message({
    //     showClose: true,
    //     message: '该用户未绑定租户，绑定租户后再进行登录',
    //     type: 'error',
    //   });
    // }
  },
};
