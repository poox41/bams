<!--
 * @Description: 资源规格管理
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-11 11:30:21
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-10 10:41:23
-->
<template>
  <div class="dataspace_list_box components">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">可视化组件列表<span class="gray"> · {{totalCount}}</span></div>
        <div class="createBtn" @click="createResourceDialog">
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索组件名称" class="search" size="small" />
    </div>

    <!-- 列表 -->
    <div class="table_list">
      <div class="table_module">
        <el-table :data="dataList" :empty-text="emptyText" style="width: 100%">
          <el-table-column prop="name" label="组件名称">
          </el-table-column>
          <el-table-column prop="status" label="组件状态" :formatter="statusFormatter">
          </el-table-column>
          <el-table-column prop="framework" label="AI框架">
            <template slot-scope="scope">
              <span>{{scope.row.framework.name}}</span>
            </template>
          </el-table-column>

          <el-table-column prop="description" label="描述">
          </el-table-column>
          <el-table-column prop="version" label="版本">
          </el-table-column>
          <el-table-column prop="created_at" :formatter="createDateFormat" label="创建时间" sortable>
          </el-table-column>
          <el-table-column label="操作" width="250">
            <template slot-scope="scope">
              <div class="check_box">
                <el-button @click="editResource(scope.row)" type="primary" size="mini">编辑</el-button>
                <el-button v-if="scope.row.status === 'enable'" @click="disable(scope.row)" size="mini" type="danger">禁用</el-button>
                <el-button v-else @click="open(scope.row)" type="primary" size="mini">启用</el-button>
                <el-button type="danger" size="mini" @click="delComponent(scope.row.id)">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>

    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="totalCount">
      <el-pagination background layout="total, prev, pager, next" :page-size="limit" :total="totalCount" :currentPage="page" @size-change="handleSizeChange" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
    <!-- dialogs -->
    <CreateResource v-if="isCreateShow" :editType="editType" :specId="specId" @closeDialog="closeResourceDialog"></CreateResource>
  </div>
</template>
<script>
import Vue from 'vue';
import { get } from 'vuex-pathify';
import CreateResource from './components/create-component.vue';
import ComponentsManagement from '@/services/components-management.service'; // eslint-disable-line


export default {
  name: 'ComponentsManagement',
  components: { CreateResource },
  data() {
    return {
      dataList: [],
      isCreateShow: false,
      editType: 'create',
      totalCount: 0,
      page: 1,
      limit: 10,
      emptyText: '暂无数据',
      search: '',
      specId: '', // 需要修改的数据id

    };
  },
  created() {
    this.$_unitDate = Vue.filter('unix_date');
    this.getDataList();
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    statusFormatter(row, i, v) {
      const type = {
        enable: '可用',
        unable: '禁用'
      };
      const h = this.$createElement;
      const dom = h('span', { class: `status ${v}` }, type[v]);
      return dom;
    },
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    },
    // 获取列表
    getDataList() {
      const data = {
        limit: this.limit,
        page: this.page,
        name: this.search
      };
      ComponentsManagement.getList(this.space.id, data).then((res) => {
        this.dataList = res.data;
        this.totalCount = res.total_count;
      });
    },
    // 新增资源规格管理
    createResourceDialog() {
      this.editType = 'create';
      this.isCreateShow = true;
    },
    // 关闭资源规格管理
    closeResourceDialog(flag) {
      this.isCreateShow = false;
      flag && this.getDataList();
    },
    // 修改资源规格管理
    editResource(row) {
      this.editType = 'edit';
      this.specId = String(row.id);
      this.isCreateShow = true;
    },
    reset(v) {
      if (!v) {
        this.searchData();
      }
    },
    searchData() {
      this.limit = 10;
      this.page = 1;
      this.getDataList();
    },
    open(row) {
      const data = {
        action: 'enable',
        value: '1'
      };
      const h = this.$createElement;
      const message = h('p', { class: 'messageNotice' }, ['是否确定启用该组件？', h('span', null, '组件启用后可在可视化画布中正常使用。')]);

      this.$confirm('', '', {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
        customClass: 'notice',
        message
      }).then(() => {
        ComponentsManagement.manage(this.space.id, row.id, data).then(() => {
          this.$message({
            showClose: true,
            message: '启用成功！',
            type: 'success'
          });
          this.searchData();
        });
      });
    },
    disable(row) {
      const data = {
        action: 'enable',
        value: '0'
      };
      const h = this.$createElement;
      const message = h('p', { class: 'messageNotice' }, ['是否确定禁用该组件？', h('span', null, '组件禁用后将不在组件列表显示，无法在画布中使用，请谨慎操作。')]);
      this.$confirm(`是否确定禁用该组件？`, '', {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
        customClass: 'notice',
        message
      }).then(() => {
        ComponentsManagement.manage(this.space.id, row.id, data).then(() => {
          this.$message({
            showClose: true,
            message: '禁用成功！',
            type: 'success'
          });
          this.searchData();
        });
      });
    },
    delComponent(id) {
      this.$confirm(`是否确定删除该组件？`, '提示', {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
        customClass: 'notice',
      }).then(() => {
        ComponentsManagement.delComponent(this.space.id, id).then(() => {
          this.$message({
            showClose: true,
            message: '删除成功！',
            type: 'success'
          });
          this.searchData();
        });
      });
    },
    // pagesize修改
    handleSizeChange(pageSize) {
      this.limit = pageSize;
      this.handleCurrentChange(this.page);
    },
    // 分页跳转
    handleCurrentChange(page) {
      this.page = page;
      this.getDataList();
    }
  }
};
</script>
<style scoped lang="scss">
.components {
  .status {
    &::before {
      content: '';
      display: inline-block;
      width: 8px;
      height: 8px;
      border-radius: 50%;
      margin-right: 5px;
    }
  }
  .enable {
    &::before {
      background: #18B073;
    }
  }
  .unable {
    &::before {
      background: rgba(0, 0, 0, 0.25);
    }
  }
}
</style>
<style lang="scss">
.notice {
  .messageNotice {
    color: rgba(0, 0, 0, 0.85);
    font-size: 16px;
    span {
      display: block;
      color: rgba(0, 0, 0, 0.65);
      font-size: 14px;
    }
  }
  .el-message-box__status {
    top: 25%;
    -webkit-transform: translateY(-50%);
    transform: translateY(-25%);
  }
}
</style>

