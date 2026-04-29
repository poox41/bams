<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-03-23 17:10:46
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-17 16:22:21
-->
<template>
  <div class="checkTableData">
    <div class="form-item-label">
      <!-- <div class="current_value" @click="show">{{chooseData[config.label]}}</div> -->
      <!-- <el-input class="current_value" :value="chooseData[config.label]" disabled size="small" /> -->
      <el-button @click="show" size="small" :disabled="config.hasOwnProperty('params') && !params">{{chooseData[config.label] ? '重新选择' : `选择${config.label === 'model_name' ? '模型' : '版本'}`}}</el-button>
      <span v-show="chooseData[config.label]" class="current_value"><i class="newiconfont icon-File"></i>{{chooseData[config.label]}}</span>
    </div>
    <el-dialog class="creat_serving_box" :close-on-click-modal="false" append-to-body :title="`选择${config.label === 'model_name' ? '模型' : '模型版本'}`" width="1100px" @open="searchData" @close="close" :visible="isshow">
      <div class="search-input">
        <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" :placeholder="config.placeholder" size="small" />
      </div>
      <el-table :data="dataList" :empty-text="emptyText" style="width: 100%" @row-click="rowClick">
        <el-table-column label="" width="100" align="center">
          <template slot-scope="scope">
            <el-radio v-if="listType === 'modelCompress'" v-model="radio" :label="scope.row.id" :disabled="scope.row.model_file_type === 'torchscript'"></el-radio>
            <el-radio v-else-if="listType === 'modelServing'" v-model="radio" :label="scope.row.id" :disabled="scope.row.ai_framework_type === 'pytorch' && scope.row.model_file_type !== 'torchscript'"></el-radio>
            <el-radio v-else v-model="radio" :label="scope.row.id"></el-radio>
            <!-- <el-button @click="choose(scope.row)" type="primary" size="small">选择</el-button> -->
          </template>
        </el-table-column>
        <el-table-column v-for="item in column" :key="item.id" :prop="item.prop" :width="item.width || ''" :label="item.label" :formatter="item.formatter" :sortable="item.sortable">
        </el-table-column>
      </el-table>
      <!-- 分页器 -->
      <div class="pagination" v-show="totalCount">
        <el-pagination background layout="total, prev, pager, next" :page-size="limit" :total="totalCount" :currentPage="page" @size-change="handleSizeChange" @current-change="handleCurrentChange">
        </el-pagination>
      </div>
      <!-- footer -->
      <span slot="footer" class="dialog-footer">
        <el-button size="mini" @click="close">
          取 消
        </el-button>
        <el-button size="mini" type="primary" @click="choose">
          确 定
        </el-button>
      </span>
    </el-dialog>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';

import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line
export default {
  props: {
    config: Object,
    listType: {
      type: String,
      default: 'modelServing' // 默认为模型服务
    }
  },
  data() {
    return {
      isshow: false,
      dataList: [],
      isCreateShow: false,
      editType: 'create',
      totalCount: 0,
      page: 1,
      limit: 10,
      search: '',
      emptyText: '暂无数据',
      chooseData: {},
      radio: ''
    };
  },
  created() {
    this.getDataList();
  },
  computed: {
    api() {
      return this.config.api;
    },
    params() {
      return this.config.params;
    },
    column() {
      return this.config.column || [];
    },
    ...get('space/*'),
  },
  methods: {
    rowClick(row) {
      // 模型压缩 模型版本选择时 torchscript不允许选择
      if (this.listType === 'modelCompress' && row.model_file_type === 'torchscript') {
        return;
      }
      // if (this.listType === 'modelServing' && row.ai_framework_type === 'pytorch') {
      //   return;
      // }
      // ai框架为pytorch的 模型， 只能选择 文件格式为 torchscript格式
      if (this.listType === 'modelServing' && row.ai_framework_type === 'pytorch' && row.model_file_type !== 'torchscript') {
        return;
      }
      this.radio = row.id;
    },
    show() {
      this.isshow = true;
    },
    close() {
      this.isshow = false;
      this.radio = '';
    },
    clear() {
      this.chooseData = {};
    },
    reset(v) {
      if (!v) {
        this.searchData();
      }
    },
    choose() {
      if (!this.radio) {
        this.$message({
          showClose: true,
          message: `请选择一个${this.config.label === 'model_name' ? '模型' : '版本'}`,
          type: 'warning'
        });
        return;
      }
      const row = this.dataList.find(i => i.id === this.radio);
      this.chooseData = row;
      this.$emit('change', this.chooseData);
      this.close();
    },
    searchData() {
      this.limit = 10;
      this.page = 1;
      this.getDataList();
    },
    // 获取列表
    getDataList() {
      const data = {
        limit: this.limit,
        page: this.page,
        q: this.search
      };
      if (this.config.hasOwnProperty('params') && !this.params) return; // eslint-disable-line
      ModelRepository[this.api](this.space.id, data, this.params).then((res) => {
        this.dataList = res.data;
        this.totalCount = res.total_count;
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
.checkTableData {
  .current_value {
    cursor: pointer;
    margin-left: 35px;
    display: flex;
    align-items: center;
    font-size: 12px;
    font-weight: 400;
    color: rgba(0, 0, 0, 0.45);
    line-height: 20px;
    margin-top: 10px;
    i {
      margin-right: 5px;
    }
  }
  /deep/ .is-disabled .el-input__inner {
    background-color: #fff !important;
    color: #606266 !important;
  }
  /deep/ .el-input,
  /deep/ .el-input .el-input__inner {
    width: 210px !important;
  }
}
.creat_serving_box {
  /deep/ .search {
    float: right;
  }
}
.form-item-label {
  .el-button--default {
    color: rgba(0, 0, 0, 0.65);
  }
}
.search-input {
  width: 100%;
  display: flex;
  // justify-content: flex-end;
  margin-bottom: 5px;
  /deep/ .el-input__validateIcon {
    display: none;
  }
}
/deep/ .el-radio__label {
  display: none;
}
.pagination {
  text-align: center;
  margin-top: 15px;
}
</style>
