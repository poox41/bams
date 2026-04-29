<!--
 * @Description: 模型压缩
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-22 09:54:11
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-13 10:27:45
-->
<template>
  <div class="manual_annotation_ist_box dataspace_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">模型压缩列表<span class="gray"> · {{total}}</span></div>
        <div class="createBtn" @click="openDialog(true)" v-permission:ModelCompression="'modelCompress.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索压缩项目名称" class="search" size="small" />
    </div>
    <!-- 标注列表 -->
    <div class="table_list">
      <el-table :data="tableData" v-loading="tableLoading" :empty-text="emptyText" style="width: 100%">
        <el-table-column prop="name" label="压缩项目名称">
        </el-table-column>
        <el-table-column prop="source_model_name" label="模型名称">
        </el-table-column>
        <el-table-column prop="model_version.model_version" label="版本">
        </el-table-column>
        <el-table-column prop="model_version.model_net" label="模板网络">
        </el-table-column>
        <el-table-column prop="compress_type" label="压缩模式">
          <template slot-scope="scope">
            <div class="status">{{scope.row.compress_type | compress_type}}</div>
          </template>
        </el-table-column>
        <el-table-column prop="compress_template" label="压缩模板">
        </el-table-column>
        <el-table-column width="180" prop="created_at" label="创建时间" sortable>
          <template slot-scope="scope">
            <span>{{ scope.row.created_at | unix_date }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template slot-scope="scope">
            <div class="check_box">
              <el-button @click="goToModelCompressionDetail(scope.row)" type="primary" size="small" v-permission:ModelCompression="'modelCompress.query'">详情</el-button>
              <el-button @click="goToSetting(scope.row)" type="primary" size="mini" v-if="settingShow(scope.row)" class="btn-item-operate" v-permission:ModelCompression="'modelCompress.manage'">配置工作台</el-button>
              <el-button @click="stopTrain(scope.row)" type="primary" size="mini" v-if="stopShow(scope.row)" class="btn-item-operate" v-permission:ModelCompression="'modelCompress.manage'">停止工作台</el-button>
              <el-button @click="cancelTrain(scope.row)" type="primary" size="mini" v-if="waitingShow(scope.row)" class="btn-item-operate" v-permission:ModelCompression="'modelCompress.manage'">取消排队</el-button>
              <el-button @click="restartTrain(scope.row)" type="primary" size="mini" v-if="restartShow(scope.row)" class="btn-item-operate" v-permission:ModelCompression="'modelCompress.manage'">重启工作台</el-button>
              <el-button @click="deleteModelCompression(scope.row)" type="danger" size="small" v-permission:ModelCompression="'modelCompress.manage'">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="total">
      <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="total" :currentPage="currentPage" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
    <!-- dialogs -->
    <OperateCompression v-if="isCreate" ref="operateCompression" @close="openDialog"></OperateCompression>
  </div>
</template>

<script>
import { get } from 'vuex-pathify';
// eslint-disable-next-line
import ModelCompression from '@/services/model-compression.service';
// dialogs
import OperateCompression from './components/operateCompression.vue';

export default {
  name: 'ModelCompressionPage',
  components: {
    OperateCompression,
  },
  data() {
    return {
      total: 0,
      isShow: true,
      tableData: [],
      tableLoading: false,
      editType: 'create',
      currentItem: {},
      currentPage: 1,
      pageSize: 10,
      emptyText: '暂无数据',
      currentPageData: [],
      search: '',
      isCreate: false
    };
  },
  created() {
    this.getCompressionList();
  },
  computed: {
    ...get('space/*'),
    // 配置是否显示
    settingShow() {
      return function (row) { // eslint-disable-line
        return row.status === 'READY';
      };
    },
    // 删除按钮是否显示
    deleteShow() {
      return function (row) { // eslint-disable-line
        return row.status === 'READY' || row.status === 'SUCCESS' || row.status === 'STOP' || row.status === 'FAILED' || row.status === 'CANCEL';
      };
    },
    // 取消排队是否显示
    waitingShow() {
      return function (row) { // eslint-disable-line
        return row.status === 'WAITING';
      };
    },
    // 终止按钮是否显示
    stopShow() {
      return function (row) { // eslint-disable-line
        return row.status === 'CREATING' || row.status === 'RUNNING' || row.status === 'PENDING';
      };
    },
    // 重启按钮是否显示
    restartShow() {
      return function (row) { // eslint-disable-line
        return row.status === 'STOP';
      };
    }
  },
  methods: {
    reset(v) {
      if (!v) {
        this.searchData();
      }
    },
    searchData() {
      this.pageSize = 10;
      this.currentPage = 1;
      this.getCompressionList();
    },
    // 获取模型压缩列表
    getCompressionList() {
      const params = {
        page: this.currentPage,
        limit: this.pageSize,
        name: this.search
      };
      this.tableLoading = true;
      ModelCompression.getList(this.space.id, params).then((res) => {
        this.tableData = res.data;
        this.total = res.total_count;
      }).finally(() => {
        this.tableLoading = false;
      });
    },
    // 删除模型压缩
    deleteModelCompression(item) {
      this.$confirm(`是否确定删除模型${item.source_model_name}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        ModelCompression.deleteModelRepo(this.space.id, item.id).then(() => {
          this.getCompressionList();
          this.$message({
            showClose: true,
            message: '压缩项目删除成功！',
            type: 'success'
          });
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // dialogs control
    openDialog(flag) {
      // this.editType = 'create';
      this.isCreate = flag;
      if (!flag) {
        this.getCompressionList();
      }
    },
    // 跳转详情页
    goToModelCompressionDetail(item) {
      this.$router.push({
        name: 'ModelCompressionDetail',
        params: {
          id: item.id,
          breadLabel: item.name
        },
      });
    },
    // pagesize修改
    handleSizeChange(pageSize) {
      this.limit = pageSize;
      this.handleCurrentChange(this.currentPage);
    },
    // 分页跳转
    handleCurrentChange(page) {
      this.currentPage = page;
      this.getCompressionList();
    }
  },
};

</script>
<style lang="scss" scoped>
.manual_annotation_ist_box {
  width: 100%;
  padding: 20px 20px 0;
  box-sizing: border-box;
  .title_box {
    width: 100%;
    font-size: 20px;
    color: #000;
    display: flex;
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
      color: #18b073;
      margin-top: 4px;
      text-align: center;
      cursor: pointer;
      .iconfont {
        font-size: 22px;
        &:hover {
          color: #18b073bf;
        }
      }
    }
  }
  .table_list {
    width: 100%;
    margin-top: 20px;
    background-color: #fff;
    color: rgba($color: #000000, $alpha: 0.8);
    font-size: 14px;
    box-shadow: 2px 0 4px 0 rgba($color: #ddd, $alpha: 0.5);
    overflow: hidden;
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
  .status {
    width: 100%;
    position: relative;
    &.gray {
      color: #8b8686;
      &:before {
        content: '';
        position: absolute;
        top: 7px;
        left: auto;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #8b8686;
        margin-left: -15px;
      }
    }
    &.running {
      &:before {
        content: '';
        position: absolute;
        top: 7px;
        left: auto;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #18b073;
        margin-left: -15px;
      }
    }
    &.creating {
      &:before {
        content: '';
        position: absolute;
        top: 7px;
        left: auto;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #2cc265;
        margin-left: -15px;
      }
    }
    &.stop {
      &:before {
        content: '';
        position: absolute;
        top: 7px;
        left: auto;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #e6a23c;
        margin-left: -15px;
      }
    }
    &.fail {
      &:before {
        content: '';
        position: absolute;
        top: 7px;
        left: auto;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #5c5c5c;
        margin-left: -15px;
      }
    }
    &.insufficient {
      &:before {
        content: '';
        position: absolute;
        top: 7px;
        left: auto;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #b64343;
        margin-left: -15px;
      }
    }
  }
}
</style>
