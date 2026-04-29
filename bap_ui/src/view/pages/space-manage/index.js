import { get } from 'vuex-pathify';
import Vue from 'vue';
// api
import NewTenantService from '@/services/new-tenant.service';

// dialogs
import CreateSpace from '../dialogs/create-space.vue';
import CreateTenant from '../dialogs/create-tenant.vue';

export default {
  name: 'SpaceManage',

  data() {
    return {
      spaceId: '',
      userList: [],
      spaceList: [],
      spaceTotal: 0,
      editType: 'create',
      curSpaceItem: {},
      curPage: 1,
      emptyText: '暂无数据',
      deletedTenant: '',
      search: '',
      limit: 10,
    };
  },

  computed: {
    ...get('space/*'),
  },

  components: {
    CreateSpace,
    CreateTenant,
  },

  created() {
    this.init();
  },

  methods: {
    init() {
      this.spaceId = this.space.id;
      this.$_unitDate = Vue.filter('unix_date');
      this.getSpaceList();
    },
    // 关闭弹层
    closeDialog() {
      this.curUserItem = {};
      this.curSpaceItem = {};
    },
    // 获取租户列表
    getSpaceList() {
      const data = {
        limit: this.limit,
        page: this.curPage,
        name: this.search,
      };
      NewTenantService.getSpacesList(data).then((res) => {
        if (res) {
          this.spaceList = res.data;
          this.spaceTotal = res.total_count;
        }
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
      this.getSpaceList();
    },
    goDetail(item) {
      this.$router.push({
        name: 'SpaceManageDetail',
        params: {
          id: item.id,
          breadLabel: item.name,
        }
      });
    },
    checkSpaceStatus() {
      this.searchData();
    },
    // 打开新建租户弹层
    openSpaceDialog() {
      this.editType = 'create';
      this.$refs.spaceDialog.show();
    },
    // 打开编辑租户名称弹层
    editSpaceDialog(item) {
      this.editType = true;
      this.curSpaceItem = item;
      this.$refs.spaceDialog.show();
    },
    // 删除租户
    deleteSpace(item) {
      const h = this.$createElement;
      this.$msgbox({
        title: '删除租户',
        message: h('div', null, [
          h('span', null, '删除租户为危险操作，请重新输入名称确认删除'),
          h('input', {
            style: {
              size: 'small',
              marginTop: '10px',
              width: '380px',
              height: '30px',
            },
            domProps: {
              value: this.deletedTenant
            },
            on: {
              input: (event) => {
                this.deletedTenant = event.target.value;
                this.$emit('input', event.target.value);
              }
            }
          }),
        ]),
        closeOnClickModal: false,
        showCancelButton: true,
        confirmButtonText: '确定',
        cancelButtonText: '取消',
      }).then(() => {
        if (item.name === this.deletedTenant) {
          NewTenantService.delTenant(item.id).then((res) => {
            if (res) {
              this.$message({
                showClose: true,
                message: '删除租户成功！',
                type: 'warning'
              });
              this.searchData();
            }
          });
          this.deletedTenant = '';
        } else {
          this.$message({
            showClose: true,
            message: '输入名称不匹配，删除失败',
            type: 'error',
          });
          this.deletedTenant = '';
        }
      }).catch(() => {
        this.deletedTenant = '';
      });
    },
    // 转换时间戳
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    },
    // 打开新增成员弹层
    addSpaceDialog(item) {
      this.editType = false;
      this.curSpaceItem = item;
      this.$refs.memberDialog.show();
    },
    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      this.getSpaceList();
    },
  },
};
