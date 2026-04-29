/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-15 14:16:56
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-06 10:11:04
 */

import { get } from 'vuex-pathify';
import Vue from 'vue';

// api
import RoleService from '@/services/rolemanage.service';

// dialogs
import CreateRole from '../dialogs/create-role.vue';

export default {
  name: 'RoleList',

  components: {
    CreateRole,
  },

  data() {
    return {
      order_type: "asc",
      permissionTree: [],
      spaceId: '',
      roles: [],
      roleDetail: {},
      rolePermission: [],
      creRole: false,
      editType: 'create',
      taggroupCount: 0,
      curPage: 1,
      pageSize: 10,
      emptyText: '暂无数据',
      currentTaggroup: {},
      currentPageData: [],
      searchInput: '',
    };
  },

  created() {
    this.init();
  },

  computed: {
    ...get('space/*'),
  },

  methods: {
    reset(v) {
      if (!v) {
        this.search();
      }
    },
    init() {
      this.$_unitDate = Vue.filter('unix_date');
      this.$_unitType = Vue.filter('dataset_type');
      this.listRole();
    },

    // dialog
    openCreRole() {
      this.editType = 'create';
      this.roleDetail = {};
      this.roleDetail.is_available = true;
      this.creRole = true;
    },
    closeExpand(node) { // 树折叠
      if (node instanceof Array) {
        node.forEach((item) => {
          // eslint-disable-next-line no-param-reassign
          item.expanded = false;
          this.closeExpand(item);
        });
      } else {
        // eslint-disable-next-line no-param-reassign
        node.expanded = false;
        this.closeExpand(node.childNodes);
      }
    },
    closeCreRole() {
      this.creRole = false;
      this.roleDetail = {};
      this.$refs.child.$refs.tree.setCheckedKeys([]);
      this.closeExpand(this.$refs.child.$refs.tree.root);
    },
    openEditRole(role) {
      RoleService.getRoleDetail(role.id).then((res) => {
        this.roleDetail = res.data;
        this.roleDetail.id = role.id;
        this.rolePermission = res.data.permission_ids;
        // this.rolePermission = ['1-1'];
        this.editType = 'edit';
        this.creRole = true;
      });
    },
    editRole(role) {
      // console.log(role);
      this.creRole = false;
      RoleService.update(role, role.id).then(() => {
        this.$message({
          showClose: true,
          message: '角色修改成功！',
          type: 'success',
        });
        this.search();
      });
    },

    // 列表排序
    changeTableSort(column) {
      this.order_type = column.order === "descending" ? "desc" : "asc";
      this.listRole();
    },
    // get list
    listRole() {
      // this.getSpaceId();
      const data = {
        // space_id: this.spaceId,
        limit: this.pageSize,
        page: this.curPage,
        order_type: this.order_type
      };
      RoleService.list(data).then((res) => {
        this.roles = res.data;
        this.taggroupCount = res.total_count;
      });
    },

    getSpaceId() {
      this.spaceId = this.space.id;
    },

    // create taggroup
    createRole(role) {
      this.creRole = false;
      if (role.is_available === undefined) {
        // eslint-disable-next-line no-param-reassign
        role.is_available = false;
      }
      RoleService.create(role).then(() => {
        this.$message({
          showClose: true,
          message: '角色创建成功！',
          type: 'success',
        });
        this.search(); // 创建完之后刷新
      });
    },

    // delete taggroup
    deleteConfirm(role) {
      const curData = role;
      this.$confirm(
        `您确定删除角色[${curData.role_name}]吗?`,
        '删除角色',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
          closeOnClickModal: false,
        }
      )
        .then(() => {
          this.deleteRole(role.id);
        })
        .catch(() => {});
    },
    deleteRole(RoleId) {
      RoleService.delete(RoleId).then(() => {
        this.$message({
          showClose: true,
          message: '角色删除成功',
          type: 'success',
        });
        this.curPage = 1;
        this.search();
      });
    },

    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      if (!this.searchInput) {
        this.listRole();
      } else {
        this.search(page);
      }
  },
    // 计算分页
    calcPageNumber(pageNum) {
      const arr = [];
      arr[0] = this.pageSize * (pageNum - 1);
      arr[1] = this.pageSize * pageNum;
      return this.roles.slice(arr[0], arr[1]);
    },

    // 转换类型
    statusFormat({ is_available }) {
      const type = {
        true: '启用',
        false: '禁用'
      };
      const h = this.$createElement;
      const dom = h('span', { class: `status ${is_available}` }, type[is_available]);
      return dom;
    },


    // 搜索
    search(page) {
      if (page) {
        this.curPage = page;
      } else {
        this.curPage = 1;
      }
      const data = {
        limit: this.pageSize,
        page: this.curPage,
        role_name: this.searchInput,
      };
      RoleService.list(data).then((res) => {
        this.roles = res.data;
        this.taggroupCount = res.total_count;
      });
    },
  },
};
