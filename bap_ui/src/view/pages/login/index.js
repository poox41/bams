/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 14:43:55
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-09 18:31:08
 */

import { get } from 'vuex-pathify';
import store from '@/store/index';
import AuthService from '@/services/auth.service';
import StorageService from '@/services/storage.service';
import PermissionService from '../../../services/permission.service';

export default {
  name: 'Login',

  data() {
    return {
      form: {
        username: '',
        password: '',
      },
      loadingStatus: false,
      sloganTitle: 'DaoCloud AI Platform',
      sloganSecond: 'Love is a touch and yet not a touch',
      // logoSrc: require('@/assets/img/login-logo.png'),  // eslint-disable-line
      rules: {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          {
            pattern: /^[a-z0-9-_]+$/,
            message: '名称只能由小写字母、数字、- 和_组成',
          },
        ],
        password: [
          { required: true, message: '请输入用户密码', trigger: 'blur' },
          {
            pattern: /^[a-zA-Z0-9]+$/,
            message: '密码只能由大小写字母、数字组成',
          },
        ],
      },
    };
  },
  computed: {
    ...get('style/*'),
    calcLogoStyle() {
      let headStyle = {};
      if (this.autoStyle.platform_name === 'DaoCloud AI Platform') {
        headStyle = {
          height: '47px',
          width: '50px',
        };
      }
      return headStyle;
    },
    calcCompanyStyle() {
      let headStyle = {};
      if (this.autoStyle.platform_name === 'DaoCloud AI Platform') {
        headStyle = {
          borderLeft: 'none',
          color: '#000',
        };
      }
      return headStyle;
    },
  },
  created() {
    this.init();
  },
  methods: {
    init() {
      // 清空状态
      if (!window.__POWERED_BY_QIANKUN__) { // eslint-disable-line
        window.localStorage.clear();
        store.set('permission/permission', {});
        store.set('space/isUserViewer', true);
        const token = StorageService.getToken();
        if (token) {
          StorageService.clear();
        }
      }
    },
    // login
    async onSubmit() {
      this.$refs.form
        .validate()
        .then(async(valid) => {
          if (valid) {
            try {
              // login
              this.loadingStatus = true;
              await AuthService.login(this.form);
              // 获取用户信息
              await AuthService.getUserInfo();
              // 获取租户信息
              const r = (await AuthService.getUserSpaces()) || [];
              // 没有绑定租户
              if (r.length === 0) {
                store.set('permission/error_info', 'noTenant');
                StorageService.saveErrorInfo('noTenant');
                this.$router.push({
                  name: 'Welcome'
                });
              } else if (r.every(item => item.spaces && item.spaces.length === 0)) {
                 // 没有绑定项目组
                store.set('permission/error_info', 'noSpace');
                StorageService.saveErrorInfo('noSpace');
                this.$router.push({
                  name: 'Welcome'
                });
              } else {
                const space_id = store.get('space/space').id;
                // 获取权限信息
                await PermissionService.getPermission(space_id);
                this.loadingStatus = false;
                // this.$router.push('Homepage');
                const res = this.$store.state.permission.permission;
                this.menuList = res.permissions;
                const status = res.role_status; // true，false表示启用与禁用，null表示租户未绑定
                if (status === false) {
                  store.set('permission/error_info', 'disable');
                  StorageService.saveErrorInfo('disable');
                  this.$router.push({
                    name: 'Welcome'
                  });
                } else if (status === null) {
                  store.set('permission/error_info', 'noMenu');
                  StorageService.saveErrorInfo('noMenu');
                  this.$router.push({
                    name: 'Welcome'
                  });
                } else if (this.menuList.length) {
                  const routerName = this.menuList[0].menu[0].route_name;
                  this.$router.push({
                    name: routerName,
                  });
                } else {
                  // 没有菜单权限
                  store.set('permission/error_info', 'noMenu');
                  StorageService.saveErrorInfo('noMenu');
                  this.$router.push({
                    name: 'Welcome'
                  });
                }
              }
            } catch (err) {
              this.loadingStatus = false;
              // this.$message({
              //   showClose: true,
              //   message: '出错啦，请重试！',
              //   type: 'error'
              // });
              // console.log('Error_Info: ', err.data.error_info);
            }
          }
        })
        .catch();
    },
  },
};
