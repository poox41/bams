import { get } from 'vuex-pathify';
// api
import MemberService from '@/services/member-manage.service';

// dialogs
import EditMember from '../dialogs/edit-member.vue';

export default {
  name: 'UserManage',
  data() {
    return {
      organization_id: '',
      userList: [],
      userTotal: 0,
      editType: false,
      curUserItem: {},
      curPage: 1,
      pageSize: 10,
      emptyText: '暂无数据',
      search: ''
    };
  },

  computed: {
    ...get('space/*'),
  },

  components: {
    EditMember,
  },

  created() {
    this.init();
  },

  methods: {
    init() {
      this.organization_id = this.space.organization_id;
      this.getUsernameList();
    },
    // 获取用户列表
    getUsernameList() {
      const data = {
        limit: this.pageSize,
        page: this.curPage,
        username: this.search,
        space_id: this.space.id
      };
      MemberService.list(data).then((res) => {
        this.userList = res.data;
        this.userTotal = res.total_count;
      });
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
    editData(userInfo) {
      const userId = this.curUserItem.id;
      const data = {
        spaceId: this.space.id,
        userId,
        id: userInfo.id
      };
      MemberService.edit(data).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '修改成功！',
            type: 'success'
          });
          this.searchData();
        }
      });
    },
    deleteUser(row) {
      this.$confirm('是否移除该成员?', "移除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        const userId = row.id;
        MemberService.delMember(this.space.id, userId).then((res) => {
          if (res) {
            this.$message({
              showClose: true,
              message: '移除成功！',
              type: 'success'
            });
            this.searchData();
          }
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消移除'
        });
      });

    },
    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      this.getUsernameList();
    },
  },
};
