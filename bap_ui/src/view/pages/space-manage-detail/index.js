import { get } from 'vuex-pathify';
import Vue from 'vue';

// api
import NewTenantService from '@/services/new-tenant.service';

// dialogs
import CreateSpace from '../dialogs/create-space.vue';
import AddMember from '../dialogs/add-member.vue';

export default {
  name: 'AllDatasetList',
  data() {
    const columns = [{
      name: '成员名称',
      key: 'username'
    }, {
      name: '邮箱',
      key: 'email'
    }];
    return {
      datasets: [],
      projectList: [],
      editType: 'create',
      currentDataset: {},
      tenantId: '',
      projectCount: 0,
      datasetCount: 0,
      allDataSetCount: 0,
      curPage: 1,
      pageSize: 10,
      emptyText: '暂无数据',
      datasetName: '',
      columns,
      search: '',
      curUserItem: {},
      curSpaceItem: {},
      editType1: true,
      deletedTenant: '',
      activeName: 'setting',
      form: {
        name: '',
        description: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入租户名称', trigger: 'change' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        registry_url: { required: true, message: '请输入租户备注', trigger: 'change' },
      },
    };
  },

  components: {
    AddMember,
    CreateSpace
  },

  created() {
    this.init();
    this.getInfo();
  },

  computed: {
    ...get('space/*'),
  },

  methods: {
    async getInfo() {
      const data = await NewTenantService.tenantDetail(this.tenantId);
      this.form = data || {};
    },
    init() {
      this.$_unitDate = Vue.filter('unix_date');
      this.$_unitType = Vue.filter('dataset_type');
      this.$_dataType = Vue.filter('data_type_filter');
      this.tenantId = this.$route.params.id;
      this.listDatasets();
      this.getProjectList();
    },
    openCreDataset() {
      this.editType = 'create';
      this.$refs.usernameDialog.show();
      this.datasetName = this.$route.params.breadLabel;
    },
    openSpace() {
      this.$refs.spaceDialog.show();
    },
    // 新增租户
    checkSpaceStatus(spaceInfo) {
      const data = {
        name: spaceInfo.spaceName,
        gpu: `${spaceInfo.gpu}`,
        cpu: `${spaceInfo.cpu}`,
        memory: `${spaceInfo.memory}`,
        short_name: spaceInfo.short_name,
        task_count: spaceInfo.task_count,
        // organization_id: '8f82256b-25ed-419a-8510-4c5b8d3a06e0'
      };
      NewTenantService.addSpace(this.tenantId, data).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '新增项目组成功！',
            type: 'success'
          });
          this.searchData();
        }
      });
    },
    closeCreDataset() {
      this.currentDataset = {};
    },
    openEditDataset(row) {
      this.$router.push({
        name: 'SpaceProjectTeam',
        params: {
          tenantId: this.tenantId,
          spaceId: row.id,
          breadLabel: row.name
        }
      });
    },

    // 获取数据集列表
    listDatasets() {
      const tenantId = this.$route.params.id;
      const data = {
        limit: this.pageSize,
        page: this.curPage,
        name: this.search,
        search_mode: 'like',
      };
      NewTenantService.memberList(tenantId, data).then((res) => {
        this.datasets = res.data;
        this.datasetCount = res.total_count;
        if (!data.version) {
          this.allDataSetCount = res.total_count;
        }
        // this.handleCurrentChange(1);
      });
    },
    getProjectList() {
      const tenantId = this.$route.params.id;
      const data = {
        limit: this.pageSize,
        page: this.curPage,
        name: this.search,
        search_mode: 'like',
      };
      NewTenantService.spaceList(tenantId, data).then((res) => {
        this.projectList = res.data;
        this.projectCount = res.total_count;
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
      if (this.activeName === 'user') {
        this.listDatasets();
      } else if (this.activeName === 'project') {
        this.getProjectList();
      }

    },
    // 打开编辑租户名称弹层
    edit() {
      this.$refs.spaceDialog.show();
    },

    updateTenant() {
      NewTenantService.updateTenant(this.tenantId, this.form).then(() => {
        this.$message({
          showClose: true,
          message: '租户信息更改成功！',
          type: 'success'
        });
      });
    },
    delTenant() {
      const item = this.form;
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
              this.$router.replace({ name: 'SpaceManage' });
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
    createDataset({ dataset, message }) {
      NewTenantService.create(this.tenantId, dataset).then(() => {
        this.$message({
          showClose: true,
          message,
          type: 'success'
        });
        this.listDatasets();
      });
    },
    closeDialog() {
      this.curUserItem = {};
    },
    createData(userInfo) {
      NewTenantService.addMember(this.tenantId, userInfo.name).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '新增成功！',
            type: 'success'
          });
          this.searchData();
        }
      });
    },
    editData(userInfo) {
      console.log(this.curUserItem.id);

      const userId = this.curUserItem.id || userInfo.name;
      const data = {
        // spaceId,
        userId,
        id: userInfo.id
      };
      NewTenantService.edit(data).then((res) => {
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
    deleteVersion(id) {
      this.$confirm('是否移除该成员?', "移除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        NewTenantService.delMember(this.tenantId, id).then((res) => {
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
    delSpace(id) {
      this.$confirm('是否删除该项目组?', "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        NewTenantService.delSpace(this.tenantId, id).then((res) => {
          if (res) {
            this.$message({
              showClose: true,
              message: '删除成功！',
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
    // 转换时间戳
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    },

    // 转换时间戳
    updateDateFormat(row) {
      return this.$_unitDate(row.updated_at);
    },

    // 转换类型
    annotationFormat(row) {
      return this.$_unitType(row.annotation_type);
    },
    // 转换类型
    dataFormat(row) {
      return this.$_dataType(row.data_type);
    },
    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      if (this.activeName === 'user') {
        this.listDatasets();
      } else if (this.activeName === 'project') {
        this.getProjectList();
      }
    },
  },
};
