<!--
 * @Description: 资源规格管理
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-11 11:30:21
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-10 18:43:10
-->
<template>
  <div class="dataspace_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">配额规格列表<span class="gray"> · {{totalCount}}</span></div>
        <div class="createBtn" @click="createResourceDialog">
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索配额规格名称" class="search" size="small" />
    </div>

    <!-- 列表 -->
    <div class="table_list">
      <div class="table_module">
        <el-table :data="dataList" :empty-text="emptyText" style="width: 100%">
          <el-table-column prop="name" label="配额规格名称" sortable>
          </el-table-column>
          <el-table-column prop="cpu" label="CPU（核）" sortable>
          </el-table-column>
          <el-table-column prop="memory" label="内存（G）" sortable>
          </el-table-column>
          <el-table-column prop="gpu" label="GPU（张）" sortable>
          </el-table-column>
          <el-table-column prop="desc" label="描述">
          </el-table-column>
          <el-table-column label="操作" width="200">
            <template slot-scope="scope">
              <div class="check_box">
                <el-button :disabled="scope.row.id === 1 || scope.row.id === 2" @click="editResource(scope.row)" type="primary" size="mini">编辑</el-button>
                <el-button :disabled="scope.row.id === 1 || scope.row.id === 2" @click="deleteResource(scope.row)" type="danger" size="mini">删除</el-button>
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
import { get } from 'vuex-pathify';
import CreateResource from './components/create-resource.vue';
import ResourceManagement from '@/services/resource-management.service'; // eslint-disable-line

export default {
  name: 'ResourceManagement',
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
      specId: '' // 需要修改的数据id
    };
  },
  created() {
    this.getDataList();
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    // 获取列表
    getDataList() {
      const data = {
        limit: this.limit,
        page: this.page,
        name: this.search
      };
      ResourceManagement.getResourceList(data).then((res) => {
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
    // 删除资源规格管理
    deleteResource(row) {
      this.$confirm(`是否确定删除配额规格${row.name}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        ResourceManagement.deleteResource(row.id).then(() => {
          this.$message({
            showClose: true,
            message: '删除成功！',
            type: 'success'
          });
          this.searchData();
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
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
<style lang="scss">
</style>

