import { get } from 'vuex-pathify';
import Vue from 'vue';
// api
import ManageService from '@/services/manage.service';

// dialogs
import CreateUsername from '../dialogs/create-username.vue';

export default {
  name: 'UserManage',
  data() {
    return {
      organization_id: '',
      userList: [],
      userTotal: 0,
      ranks: [{
        name: "超级管理员",
        id: "platform_admin",
      },
      {
        name: "普通用户",
        id: "platform_member",
      }],
      editType: false,
      curUserItem: {},
      curPage: 1,
      pageSize: 10,
      currentPageData: [],
      emptyText: '暂无数据',
      search: '',
    };
  },

  computed: {
    ...get('space/*'),
    ...get('auth/*'),
    isSelf() {
      // 自己不能操作自己
      // eslint-disable-next-line
      return function(username) {
        return username === this.userInfo.username;
      };

    }
  },

  components: {
    CreateUsername,
  },

  created() {
    this.$_unitDate = Vue.filter('unix_date');
    this.init();
  },

  methods: {
    init() {
      this.organization_id = this.space.organization_id;
      this.getUsernameList();
    },
    // 检查用户是否被禁止 => class
    tableRowClassName(row) {
      if (row.is_frozen) {
        return 'warning-row';
      }
      return '';
    },
    reset(v) {
      if (!v) {
        this.searchData();
      }
    },
    searchData() {
      this.limit = 10;
      this.curPage = 1;
      this.getUsernameList();

    },
    // 获取用户列表
    getUsernameList() {
      const data = {
        limit: this.pageSize,
        page: this.curPage,
        username: this.search,
      };
      ManageService.list(data).then((res) => {
        // if (res.data.length) {
          res.data.map((item) => {
            const obj = item;
            obj.platform_name = item.platform_role === 'platform_admin' ? '超级管理员' : '普通用户';
            return obj;
          });
          this.userList = res.data;
          this.userTotal = res.total_count;
        // }
      });
    },
    // 增加用户
    addUserName(data) {
      ManageService.add(data).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '新建用户成功！',
            type: 'success'
          });
          this.getUsernameList();
        }
      });
    },
    // 编辑用户
    editUserName(userInfo) {
      const userId = this.curUserItem.id;
      const {
        username, email, platform_role
      } = userInfo;
      const data = {
        username: username,
        email: email,
        platform_role: platform_role,
      };
      ManageService.update(userId, data).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '用户信息更改成功！',
            type: 'success'
          });
          this.getUsernameList();
        }
      });
    },
    // 判断用户新建or修改
    checkUserStatus(data) {
      if (this.editType) {
        this.editUserName(data);
      } else {
        this.addUserName(data);
      }
    },
    // 打开新建用户弹层
    openUserDialog() {
      this.editType = false;
      this.$refs.usernameDialog.show();
    },
    // 打开编辑用户弹层
    editUserDialog(item) {
      this.editType = true;
      this.curUserItem = item;
      this.$refs.usernameDialog.show();
    },
    // 关闭弹层
    closeDialog() {
      this.curUserItem = {};
      this.curSpaceItem = {};
      this.editType = false;
    },
    // 禁用&&启用用户
    deleteUser(row) {
      const userId = row.id;
      const data = {
        is_frozen: !row.is_frozen,
      };
      ManageService.update(userId, data).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '用户状态更改成功！',
            type: 'warning'
          });
          this.getUsernameList();
        }
      });
    },

    // 转换时间戳
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    },

    // 转换时间戳
    updateDateFormat(row) {
      return this.$_unitDate(row.updated_at);
    },

    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      this.getUsernameList();
    },
  },
};
