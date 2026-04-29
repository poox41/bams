<!--
 * @Description: 版本详情列表
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-21 15:53:49
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-02 14:27:06
-->
<template>
  <div class="model-repository-container dataset_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">{{$route.params.breadLabel}}<span class="gray"> · {{totalCount}}</span></div>
        <div class="createBtn" @click="createVersion" v-permission:ModelRepoList="'modelRepo.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <el-button v-permission:ModelRepoList="'modelRepo.manage'" @click="deleteModel" size="mini">删除模型</el-button>
    </div>

    <!-- 版本列表 -->
    <div class="table_list">
      <div class="table_module">
        <div class="table_header">
          <div class="table_name">
            <span>版本列表</span>
          </div>
          <div class="">
            <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索模型版本" class="search" size="small" />
          </div>
        </div>
        <el-table :data="dataList" :empty-text="emptyText" style="width: 100%">
          <el-table-column
            prop="model_version"
            label="版本号">
          </el-table-column>
          <el-table-column
            prop="ai_framework_type"
            label="AI框架">
          </el-table-column>
          <el-table-column
            prop="model_net"
            label="模型网络">
          </el-table-column>
          <el-table-column
            prop="predict_status"
            label="推理服务状态">
            <template slot-scope="scope">
              <p class="status-algorithm">
                <i v-if="scope.row.predict_status" class="newiconfont icon-Dot-01 icon-running icon-item" :class="{'icon-warning': scope.row.predict_status === 'PENDING','icon-error': scope.row.predict_status === 'FAILED','icon-stop': scope.row.predict_status === 'STOP' || scope.row.predict_status === 'WAITING', 'icon-success': scope.row.predict_status === 'SUCCESS'}"></i>
                <span>{{ scope.row.predict_status | train_status_filter }} </span>
              </p>
            </template>
          </el-table-column>
          <el-table-column
            prop="desc"
            label="描述">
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
          <el-table-column label="操作" width="260" >
            <template slot-scope="scope">
              <div class="check_box">
                <el-button v-permission:ModelRepoList="'modelRepo.query'" @click="checkDetail(scope.row)" type="primary" size="mini">详情</el-button>
                <el-button v-permission:ModelRepoList="'modelRepo.manage'" @click="editVersion(scope.row)" type="primary" size="mini">编辑</el-button>
                <el-button v-permission:ModelRepoList="'modelRepo.manage'" @click="deleteVersion(scope.row)" type="danger" size="mini">删除</el-button>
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
    <EditVersionInfo v-if="isEditShow" :repoId="repoId" :versionInfo="versionInfo" @closeDialog="closeVersionInfo"></EditVersionInfo>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import EditVersionInfo from '../components/edit-version-info.vue';
import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line

export default {
  name: 'RepositoryVersionList',
  components: { EditVersionInfo },
  data() {
    return {
      dataList: [],
      totalCount: 0,
      page: 1,
      limit: 10,
      emptyText: '暂无数据',
      search: '',
      repoName: '', // 需要修改的数据name
      repoId: '', // 需要修改的数据id
      isEditShow: false,
      versionInfo: {}
    };
  },
  created() {
    this.repoName = this.$route.params.breadLabel;
    this.repoId = this.$route.params.id;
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
        q: this.search
      };
      ModelRepository.getVersionlList(this.space.id, data, this.repoId).then((res) => {
        this.dataList = res.data;
        this.totalCount = res.total_count;
      });
    },
    // 新增版本
    createVersion() {
      this.$router.push({
        name: 'CreateVersion',
        params: {
          id: this.repoId,
        }
      });
    },
    // 查看详情
    checkDetail(row) {
      this.$router.push({
        name: 'VersionDetail',
        params: {
          repoId: this.repoId,
          versionId: row.id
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
    // 删除版本
    deleteVersion(row) {
      this.$confirm(`是否确定删除版本${row.model_version}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        ModelRepository.deleteVersion(this.space.id, this.repoId, row.id).then(() => {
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
    // 删除模型
    deleteModel() {
      this.$confirm(`是否确定删除模型${this.repoName}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        ModelRepository.deleteModel(this.space.id, this.$route.params.id).then(() => {
          this.$message({
            showClose: true,
            message: '删除成功！',
            type: 'success'
          });
          this.$router.push({ name: 'ModelRepoList' });
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // 编辑版本
    editVersion(row) {
      // this.$router.push({
      //   name: 'CreateVersion',
      //   params: {
      //     id: this.repoId,
      //   },
      //   query: {
      //     vid: row.id
      //   }
      // });
      this.versionInfo = row;
      this.isEditShow = true;
    },
    // 修改版本信息
    editVersionInfo() {
      this.isEditShow = true;
    },
    closeVersionInfo(flag) {
      this.isEditShow = false;
      flag && this.getDataList();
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
