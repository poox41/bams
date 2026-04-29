/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 14:43:55
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-29 16:26:22
 */
import { get } from 'vuex-pathify';

// api
import ManageService from '@/services/manage.service';
import AuthService from '@/services/auth.service';

// dialogs
import UpdatePassword from '../dialogs/update-password.vue';

export default {
  name: 'Personage',
  data() {
    return {
      curUserInfo: {},
      setting: {
        expandTrigger: 'hover',
        value: 'id',
        label: 'short_name',
        children: 'spaces'
      },
      spaceName: []
    };
  },

  computed: {
    ...get('auth/*'),
    ...get('space/*'),
  },

  components: {
    UpdatePassword,
  },

  created() {
    this.spaceName = [this.tenant.id, this.space.id];
    this.init();
  },

  methods: {
    init() {
      const {
        username, platform_role, email, phone_number, created_at,
      } = this.userInfo;
      this.curUserInfo.username = username;
      this.curUserInfo.email = email;
      this.curUserInfo.spaceName = this.filterSpacesData();
      this.curUserInfo.phone_number = phone_number;
      this.curUserInfo.created_at = created_at;
      this.curUserInfo.platform_role = platform_role === 'platform_member' ? '普通用户' : '超级管理员';
    },
    // 清洗租户数据，返回字符串
    filterSpacesData() {
      let nameList = '';
      this.spaces.forEach((element) => {
        nameList = `${nameList}、${element.name}`;
      });
      return nameList.slice(1);
    },

    // 打开修改密码弹层
    openPasswordDialog() {
      this.$refs.passwordDialog.show();
    },

    // 更新密码
    updatePassword(info) {
      const userId = this.userInfo.id;
      const data = {
        new_password: info.password,
        old_password: info.passwordOld,
      };
      ManageService.updatePassword(userId, data).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '用户密码更新成功！',
            type: 'success'
          });
          AuthService.logout();
        }
      });
    },

  }
};
