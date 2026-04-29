<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-27 10:41:52
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-12 15:53:24
-->
<template>
  <div class="project_team_box">
    <el-tabs v-model="activeName">
      <el-tab-pane label="设置" name="setting">
        <div class="setting-content">
          <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent class="setting-form">
            <el-form-item label="项目组名称" prop="name">
              <el-input class="input_w" v-model="form.name" disabled size="small" placeholder="请输入项目组名称">
              </el-input>
            </el-form-item>

            <!-- cpu -->
            <el-form-item label="CPU" prop="cpu">
              <el-input-number v-model="form.cpu" placeholder="请输入cpu" :precision='2' :min="1" :max="cpu" size="small" controls-position="right"></el-input-number><span class="unit">核</span><span class="remain">剩余 {{cpu}} 核</span>
            </el-form-item>
            <!-- memory -->
            <el-form-item label="内存" prop="memory">
              <el-input-number v-model="form.memory" placeholder="请输入内存" :precision='2' :min="1" :max="memory" size="small" controls-position="right"></el-input-number><span class="unit">G</span><span class="remain">剩余 {{memory}} G</span>
            </el-form-item>
            <!-- gpu -->
            <el-form-item label="GPU" prop="gpu">
              <el-input-number v-model="form.gpu" placeholder="请输入gpu" :min="0" :precision='0' :max="gpu" size="small" controls-position="right"></el-input-number><span class="unit">张</span><span class="remain">剩余 {{gpu}} 张</span>
            </el-form-item>
            <el-form-item label="任务数" prop="task_count">
              <el-input-number v-model="form.task_count" placeholder="请输入任务数" :min="0" :precision='0' size="small" controls-position="right"></el-input-number><span class="unit">个</span>
            </el-form-item>
            <el-form-item label="简称" prop="short_name">
              <el-input v-model="form.short_name" maxlength="45" placeholder="请输入简称" />
            </el-form-item>
          </el-form>
          <div class="setting-btn">
            <el-button size="small" type="primary" @click="updateSpace">保存</el-button>
          </div>
        </div>

      </el-tab-pane>
      <el-tab-pane label="成员列表" name="user">
        <div class="head-form">
          <!-- 标题栏 -->
          <div class="title_box">
            <el-button type="primary" class="title_btn" size="mini" @click="openCreDataset"><i class="iconfont icon-add"></i>添加成员</el-button>
          </div>
          <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索成员" class="search" size="small" />

        </div>

        <!-- 成员列表 -->
        <div class="table_list">
          <div class="table_module">
            <el-table :data="datasets" :empty-text="emptyText" style="width: 100%">
              <el-table-column show-overflow-tooltip v-for="i in columns" :key="i.key" :prop="i.key" :label="i.name" :sortable="i.sortable" :formatter="i.formatter">
              </el-table-column>
              <el-table-column label="操作" width="200">
                <template slot-scope="scope">
                  <div class="check_box">
                    <el-button size="small" type="primary" @click="openEditRole(scope.row)">编辑</el-button>
                    <el-button @click="delUser(scope.row.id)" type="danger" size="mini">移除</el-button>
                  </div>
                </template>
              </el-table-column>
            </el-table>
          </div>

        </div>

        <!-- 分页器 -->
        <div class="pagination" v-show="datasetCount">
          <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="datasetCount" :currentPage="curPage" @current-change="handleCurrentChange">
          </el-pagination>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- dialogs -->
    <add-member ref="usernameDialog" :tenantId="tenantId" :editType="editType" :usernameData="curUserItem" @createData="createData" @editData="editData" @close="closeDialog">
    </add-member>
  </div>
</template>

<script>
import { get } from 'vuex-pathify';
import Vue from 'vue';

// api
import NewTenantService from '@/services/new-tenant.service';
import ManageService from '@/services/manage.service';
// dialogs
import { cloneDeep } from 'lodash';
import AddMember from '../dialogs/add-member.vue';

export default {
  name: 'AllDatasetList',
  data() {
    const columns = [{
      name: '成员名称',
      key: 'username'
    }, {
      name: '项目组角色',
      key: 'role_name'
    }];
    return {
      datasets: [],
      editType: 'create',
      currentDataset: {},
      spaceId: '',
      tenantId: '',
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
      spaceData: {},
      form: {
        name: '',
        gpu: 1,
        cpu: 1,
        memory: 1,
        task_count: 1,
        short_name: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入项目组名称', trigger: 'blur' },
          { pattern: /^[a-z]{1}[a-z0-9-]*$/, message: '名称只能由小写英文开头，包含字母、数字和-' },
        ],
        cpu: [
          { required: true, message: '请输入cpu数量', trigger: 'blur' },
          // { pattern: /^[0-9]*$/, message: '必须为整数', trigger: 'blur' }
        ],
        gpu: [
          { required: true, message: '请输入gpu数量', trigger: 'blur' },
          { pattern: /^[0-9]*$/, message: '必须为整数', trigger: 'blur' }
        ],
        memory: [
          { required: true, message: '请输入内存数量', trigger: 'blur' },
          // { pattern: /^[0-9]*$/, message: '必须为整数', trigger: 'blur' }
        ],
        task_count: [
          { required: true, message: '请输入任务数', trigger: 'blur' },
          { pattern: /^[0-9]*$/, message: '必须为整数', trigger: 'blur' }
        ],
        short_name: [
          { required: true, message: '请输入简称', trigger: 'change' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '简称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
      },
      config: {
      }
    };
  },

  components: {
    AddMember,
  },

  created() {
    this.init();
  },
  watch: {
    spaceData: {
      immediate: true,
      deep: true,
      handler(newData) {
        if (newData) {
          this.form.name = newData.name;
          this.form.gpu = Math.round(newData.gpu) || 0;
          this.form.task_count = Math.round(newData.task_count) || 1;
        }
      },
    }
  },
  computed: {
    ...get('space/*'),
    cpu() {
      const c_cpu = Math.round(this.spaceData.cpu) || 0;
      if (!this.config.CPU) return 0;
      return this.config.CPU.config_value - this.config.CPU.used_value + c_cpu;
    },
    gpu() {
      const c_gpu = Math.round(this.spaceData.gpu) || 0;
      if (!this.config.GPU) return 0;
      return this.config.GPU.config_value - this.config.GPU.used_value + c_gpu;
    },
    memory() {
      const c_memory = Math.round(this.spaceData.memory) || 0;
      if (!this.config.MEMORY) return 0;
      return this.config.MEMORY.config_value - this.config.MEMORY.used_value + c_memory;
    }
  },

  methods: {
    async getInfo() {
      const data = await NewTenantService.spaceDetail(this.tenantId, this.spaceId);
      this.form = data || {};
      this.spaceData = cloneDeep(data) || {};
    },
    init() {
      this.$_unitDate = Vue.filter('unix_date');
      this.$_unitType = Vue.filter('dataset_type');
      this.$_dataType = Vue.filter('data_type_filter');
      this.tenantId = this.$route.params.tenantId;
      this.spaceId = this.$route.params.spaceId;
      this.getSetting();
      this.getInfo();
      this.userList();
    },
    async getSetting() {
      const data = await ManageService.getResource();
      this.config = data.settings;
    },
    openCreDataset() {
      this.editType = 'create';
      this.$refs.usernameDialog.show();
      this.datasetName = this.$route.params.breadLabel;
    },
    closeDialog() {
      this.curUserItem = {};
    },
    openEditRole(row) {
      this.editType = 'edit';
      this.$refs.usernameDialog.show();
      this.datasetName = this.$route.params.breadLabel;
      this.curUserItem = row;
    },
    // 新增租户
    checkSpaceStatus(spaceInfo) {
      const data = {
        name: spaceInfo.name,
        gpu: `${spaceInfo.gpu}`,
        cpu: `${spaceInfo.cpu}`,
        memory: `${spaceInfo.memory}`,
        description: '',
        organization_id: this.space.organization_id,
        short_name: spaceInfo.name,
        task_count: spaceInfo.task_count,
      };
      NewTenantService.addSpace(data).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '新增项目组成功！',
            type: 'success'
          });
          this.getSpaceList();
        }
      });
    },

    // 获取数据集列表
    userList() {
      const data = {
        limit: this.pageSize,
        page: this.curPage,
        name: this.search,
        search_mode: 'like',
      };
      NewTenantService.userList(this.tenantId, this.spaceId, data).then((res) => {
        this.datasets = res.data;
        this.datasetCount = res.total_count;
        if (!data.version) {
          this.allDataSetCount = res.total_count;
        }
        // this.handleCurrentChange(1);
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
      this.userList();

    },
    updateSpace() {
      const data = {
        name: this.form.name,
        gpu: `${this.form.gpu}`,
        cpu: `${this.form.cpu}`,
        memory: `${this.form.memory}`,
        short_name: this.form.short_name,
        task_count: this.form.task_count,
        // organization_id: this.form.organization_id
      };
      this.$refs.form.validate((valid) => {
        if (valid) {
          NewTenantService.updateSpace(this.tenantId, this.spaceId, data).then(() => {
            this.$message({
              showClose: true,
              message: '项目组信息更改成功！',
              type: 'success'
            });
            this.getSetting();
            this.getInfo();
          });
        }
        return false;
      });

    },
    createData(userInfo) {
      const data = {
        space_role_id: userInfo.id
      };
      NewTenantService.createUser(this.tenantId, this.spaceId, userInfo.name, data).then((res) => {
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
      const data = {
        space_role_id: userInfo.id
      };
      NewTenantService.editUser(this.tenantId, this.spaceId, userInfo.name, data).then((res) => {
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
    delUser(id) {
      this.$confirm('是否移除该成员?', "移除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        NewTenantService.delUser(this.tenantId, this.spaceId, id).then((res) => {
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
      this.userList();
    },
  },
};

</script>
<style lang="scss" scoped>
.project_team_box {
  width: 100%;
  padding: 20px 20px 0;
  box-sizing: border-box;
  /deep/ .el-tabs__header {
    padding: 0 20px;
    background: #fff;
  }

  .unit {
    margin-left: 10px;
    display: inline-block;
    width: 20px;
  }
  .remain {
    margin-left: 10px;
    font-weight: 400;
    color: rgba(0, 0, 0, 0.45);
    font-size: 14px;
  }
  .setting-content {
    background: #fff;
    padding: 50px 0;
    /deep/ .el-select .el-input,
    /deep/ .el-input-number,
    /deep/ .el-input,
    /deep/ .el-textarea {
      width: 260px !important;
    }
    /deep/ .el-input-number .el-input__inner {
      text-align: left !important;
    }
    .setting-form {
      .el-input,
      .el-textarea {
        width: 360px;
      }
    }
    .setting-btn {
      margin-left: 100px;
    }
  }

  .head-form {
    display: flex;
    align-items: center;
    .search {
      width: 360px;
    }
  }
  .title_box {
    width: 100%;
    font-size: 20px;
    color: #000;
    display: flex;
    align-items: center;
    .title_btn {
      display: flex;
      align-items: center;
      .iconfont {
        font-size: 14px;
        margin-right: 5px;
      }
    }
    .text {
      float: left;
    }
    .gray {
      display: inline-block;
      font-size: 20px;
      color: rgba($color: #000000, $alpha: 0.4);
      padding: 0 24px 0 10px;
    }
    .createBtn {
      width: 23px;
      height: 23px;
      line-height: 23px;
      color: #4f7dfe;
      margin-top: 4px;
      text-align: center;
      cursor: pointer;
      .iconfont {
        font-size: 22px;
        &:hover {
          color: #93afff;
        }
      }
    }
  }
  .table_list {
    width: 100%;
    margin-top: 20px;
    // background-color: #fff;
    color: rgba($color: #000000, $alpha: 0.8);
    font-size: 14px;
    // box-shadow: 2px 0 4px 0 rgba($color: #ddd, $alpha: 0.5);
    overflow: hidden;
    .table_module {
      margin-bottom: 20px;
    }
    .table_header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: #fff;
      border-bottom: 1px solid rgba(0, 0, 0, 0.1);
      height: 50px;
      padding: 0 20px;
      .table_name {
        i {
          font-size: 14px;
          margin-right: 10px;
          color: #597ef7;
        }
        span {
          font-weight: 500;
          color: #000000;
          font-size: 14px;
        }
      }
      .operator {
        span {
          font-size: 14px;
          font-weight: 400;
          color: #18B073;
          margin-left: 10px;
          cursor: pointer;
        }
      }
    }
    .tips {
      color: #409eff;
      font-size: 12px;
      font-weight: 500;
      // border-radius: 3px;
      margin-right: 5px;
    }
    .warning-row {
      background-color: rgba(245, 107, 107, 0.1);
    }
    .member_item {
      height: 24px;
      line-height: 24px;
      padding: 0 5px;
      margin-right: 10px;
      background-color: #f2f6fc;
      float: left;
      &:last-child {
        margin-right: 0;
      }
      .del {
        display: inline-block;
        width: 16px;
        color: #ef4646;
        text-align: center;
      }
    }
  }
  .table_list_space {
    .el-table--enable-row-hover .el-table__body tr:hover > td {
      background-color: #fff;
    }
  }
  .pagination {
    width: 100%;
    margin-top: 30px;
    text-align: center;
    overflow: hidden;
  }
}
</style>
