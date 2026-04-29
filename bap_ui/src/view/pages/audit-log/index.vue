<!--
 * @Description: 审计日志
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-14 10:48:10
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-10 10:39:37
-->
<template>
  <div class="dataspace_list_box audit-log">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">审计日志列表<span class="gray"> · {{totalCount}}</span></div>
      </div>
    </div>
    <!-- 列表 -->
    <div class="table_list table-content">
      <div class="content-search">
        <el-form class="search-form" :model="searchForm" label-width="80px" ref="form" @submit.native.prevent>
          <el-form-item label="请求方式">
            <el-select v-model="searchForm.request_method" size="small">
              <el-option v-for="(item, index) in requestType" :key="index" :label="item.name" :value="item.type">
              </el-option>
            </el-select>
          </el-form-item>
          <el-form-item label="操作详情" prop="detail">
            <el-input v-model="searchForm.detail" auto-complete="off" size="small"></el-input>
          </el-form-item>
          <el-form-item label="操作人" prop="username">
            <el-input v-model="searchForm.username" auto-complete="off" size="small"></el-input>
          </el-form-item>
          <el-form-item label="时间区间" prop="time">
            <el-date-picker v-model="searchForm.time" type="daterange" unlink-panels size="small" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" :picker-options="pickerOptions">
            </el-date-picker>
          </el-form-item>
        </el-form>
        <div class="btn-operate">
          <el-button size="mini" @click="resetForm">重置</el-button>
          <el-button size="mini" type="primary" @click="searchData">搜索</el-button>
        </div>
      </div>
      <div class="table_module">
        <el-table :data="dataList" :empty-text="emptyText" style="width: 100%">
          <el-table-column prop="id" label="ID" sortable>
            <template slot-scope="scope">
              <span>{{ (page - 1) * limit + (scope.$index + 1)}}</span>
            </template>
          </el-table-column>
          <el-table-column prop="detail" label="操作详情" show-overflow-tooltip>
          </el-table-column>
          <el-table-column prop="request_path" label="请求 URL" show-overflow-tooltip>
            <template slot-scope="scope">
              <span class="request-url">{{ scope.row.request_path }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="request_params" label="请求参数" width="200px">
            <template slot-scope="scope">
              <el-tooltip placement="bottom" effect="dark">
                <div slot="content" v-html="scope.row.request_params"></div>
                <div class="request-params">{{ scope.row.request_params }}</div>
              </el-tooltip>
            </template>
          </el-table-column>
          <el-table-column prop="request_method" label="请求方式">
          </el-table-column>
          <el-table-column prop="request_result" label="请求状态" :formatter="request_result">
          </el-table-column>
          <el-table-column prop="request_ip" label="操作人 IP 地址">
          </el-table-column>
          <el-table-column prop="username" label="操作人">
          </el-table-column>
          <el-table-column prop="created_at" label="操作时间" :formatter="createDateFormat" show-overflow-tooltip sortable>
          </el-table-column>
        </el-table>
      </div>
    </div>
    <!-- 分页器 -->
    <div class="pagination" v-show="totalCount">
      <el-pagination background layout="total, prev, pager, next" :page-size="limit" :total="totalCount" :currentPage="page" @size-change="handleSizeChange" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
  </div>
</template>
<script>
import Vue from 'vue';
import { get } from 'vuex-pathify';
import moment from 'moment'; // eslint-disable-line
import AuditLogService from '@/services/audit-log.service'; // eslint-disable-line

export default {
  name: 'AuditLog',
  data() {
    return {
      dataList: [],
      totalCount: 0,
      page: 1,
      limit: 10,
      emptyText: '暂无数据',
      pickerOptions: {
        shortcuts: [{
          text: '最近一天',
          onClick(picker) {
            const end = new Date();
            const start = new Date();
            start.setTime(start.getTime() - 3600 * 1000 * 24);
            picker.$emit('pick', [start, end]);
          }
        }, {
          text: '最近一周',
          onClick(picker) {
            const end = new Date();
            const start = new Date();
            start.setTime(start.getTime() - 3600 * 1000 * 24 * 7);
            picker.$emit('pick', [start, end]);
          }
        }, {
          text: '最近一个月',
          onClick(picker) {
            const end = new Date();
            const start = new Date();
            start.setTime(start.getTime() - 3600 * 1000 * 24 * 30);
            picker.$emit('pick', [start, end]);
          }
        }]
      },
      searchForm: {
        request_method: '',
        detail: '',
        username: '',
        time: []
      },
      // 请求方式
      requestType: [
        { name: '全部', type: '' },
        { name: 'POST', type: 'POST' },
        { name: 'GET', type: 'GET' },
        { name: 'PUT', type: 'PUT' },
        { name: 'PATCH', type: 'PATCH' },
        { name: 'DELETE', type: 'DELETE' },
      ],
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
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    },
    request_result(row) {
      const data = {
        SUCCESS: '成功',
        FAILED: '失败'
      };
      return data[row.request_result] || '-';
    },
    // 获取列表
    getDataList() {
      const {
        request_method, detail, username, time
      } = this.searchForm;

      const data = {
        limit: this.limit,
        page: this.page,
        request_method,
        detail,
        username,
      };
      if (time.length) {
        data.begin_time = parseInt(moment(time[0]).valueOf() / 1000); // eslint-disable-line
        data.end_time = parseInt(moment(time[1]).valueOf() / 1000); // eslint-disable-line
      }
      AuditLogService.list(this.space.id, data).then((res) => {
        this.dataList = res.data;
        this.totalCount = res.total_count;
      });
    },
    // 搜索
    searchData() {
      console.log(this.searchForm);
      this.limit = 10;
      this.page = 1;
      this.getDataList();
    },
    // 重置
    resetForm() {
      this.limit = 10;
      this.page = 1;
      this.searchForm = {
        request_method: '',
        detail: '',
        username: '',
        time: []
      };
      this.getDataList();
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
<style lang="scss" scoped>
.audit-log {
  .content-search {
    display: flex;
    align-items: center;
    height: 72px;
    padding-right: 15px;
    background-color: #fff;
    border-bottom: 1px solid #e6e9ee;
  }
  .btn-operate {
    width: 150px;
    display: flex;
    margin-left: 10px;
  }
  .request-url {
    color: #18B073;
  }
  .request-params {
    background: #f5f5f5;
    width: 200px;
    padding: 0 5px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
}
/deep/ .content-search .search-form {
  height: 100%;
  display: flex !important;
  align-items: center;
  .el-form-item {
    margin-bottom: 0;
  }
}
</style>

