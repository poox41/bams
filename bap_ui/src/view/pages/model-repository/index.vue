<!--
 * @Description: 模型仓库
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-21 14:37:11
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-15 10:59:38
-->
<template>
  <div class="model-repository-container dataspace_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">模型仓库列表<span class="gray"> · {{totalCount}}</span></div>
        <div class="text">
          平台模型总数<span class="gray"> · {{ versionTotalCount }}</span>
        </div>
        <div class="createBtn" @click="createResourceDialog" v-permission:ModelRepoList="'modelRepo.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <div class="search-box">
        <el-select v-model="model_type" size="small" @change="searchData">
          <el-option
            v-for="item in modelType"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          >
          </el-option>
        </el-select>
        <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索模型名称" class="search" size="small" />
      </div>
    </div>
    <!-- 列表 -->
    <div class="table_list">
      <div class="table_module">
        <el-table :data="dataList" :empty-text="emptyText" style="width: 100%">
          <el-table-column
            prop="model_name"
            label="模型名称">
          </el-table-column>
          <el-table-column
            label="模型类型">
            <template slot-scope="scope">
              <span>{{ scope.row.model_type | annotation_type_filter }}</span>
            </template>
          </el-table-column>
          <el-table-column
            prop="version_count"
            label="版本个数">
          </el-table-column>
          <el-table-column
            prop="desc"
            label="简介">
          </el-table-column>
          <el-table-column
            width="180"
            prop="created_at"
            label="创建时间"
            sortable
          >
            <template slot-scope="scope">
              <span>{{ scope.row.created_at | unix_date }}</span>
            </template>
          </el-table-column>
          <el-table-column
            prop="username"
            label="创建人">
          </el-table-column>
          <el-table-column label="操作" width="315" >
            <template slot-scope="scope">
              <div class="check_box">
                <el-button v-permission:ModelRepoList="'modelRepo.query'" @click="checkDetail(scope.row)" type="primary" size="mini">详情</el-button>
                <el-button v-permission:ModelRepoList="'modelRepo.manage'" @click="editModel(scope.row)" type="primary" size="mini">编辑</el-button>
                <el-button v-permission:ModelRepoList="'modelRepo.manage'" @click="createVersion(scope.row)" type="primary" class="btn-item-operate" size="mini">新增版本</el-button>
                <el-button v-permission:ModelRepoList="'modelRepo.manage'" @click="deleteModel(scope.row)" type="danger" size="mini">删除</el-button>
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
    <CreateRepository v-if="isCreateShow" :repoId="repoId" :editType="editType" @closeDialog="closeRepositoryDialog"></CreateRepository>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import CreateRepository from './components/create-repository.vue';
import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line

export default {
  name: 'ModelRepository',
  components: { CreateRepository },
  data() {
    return {
      dataList: [],
      isCreateShow: false,
      editType: 'create',
      totalCount: 0,
      versionTotalCount: 0,
      page: 1,
      limit: 10,
      model_type: '',
      emptyText: '暂无数据',
      search: '',
      repoId: '',
      modelType: [
        { label: '所有类型', value: '' },
        { label: '图片检测', value: 'img_detect' },
        { label: '图片分类', value: 'img_classification' },
        { label: '文本分类', value: 'text_classification' },
        { label: '文本检测', value: 'text_detect' }
      ]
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
        q: this.search,
        model_type: this.model_type
      };
      ModelRepository.getModelList(this.space.id, data).then((res) => {
        this.dataList = res.data;
        this.totalCount = res.total_count;
        this.versionTotalCount = res.version_total_count;
      });
    },
    // 新增模型
    createResourceDialog() {
      this.editType = 'create';
      this.isCreateShow = true;
    },
    // 关闭模型
    closeRepositoryDialog(flag) {
      this.isCreateShow = false;
      flag && this.getDataList();
    },
    // 编辑模型
    editModel(row) {
      this.editType = 'edit';
      this.isCreateShow = true;
      this.repoId = row.id;
    },
    // 查看详情
    checkDetail(row) {
      this.$router.push({
        name: 'VersionList',
        params: {
          id: row.id,
          breadLabel: row.model_name
        }
      });
    },
    // 新增版本
    createVersion(row) {
      this.$router.push({
        name: 'CreateVersion',
        params: {
          id: row.id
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
      this.page = 1;
      this.getDataList();
    },
    // 删除模型
    deleteModel(row) {
      this.$confirm(`是否确定删除模型${row.model_name}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        ModelRepository.deleteModel(this.space.id, row.id).then(() => {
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
<style lang="scss" scoped></style>
