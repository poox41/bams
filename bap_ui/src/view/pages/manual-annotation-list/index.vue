<template>
  <div class="manual_annotation_ist_box">
    <!-- 标题栏 -->
    <div class="title_box">
      <div class="text">数据标注<span class="gray"> · {{annotationCount}}</span></div>
      <div class="createBtn" @click="openDialog">
        <i class="iconfont icon-add"></i>
      </div>
    </div>

    <!-- 标注列表 -->
    <div class="table_list">
      <el-table
        :data="autoAnnotation"
        v-loading="tableLoading"
        :empty-text="emptyText"
        style="width: 100%">
        <el-table-column type="expand">
          <template slot-scope="props">
            <el-form label-position="left" inline class="table_expand_box">
              <el-form-item label="标注ID：">
                <span>{{ props.row.id}}</span>
              </el-form-item>
              <el-form-item label="识别准确率：">
                <span>{{ props.row.average_accuracy ? Number(props.row.average_accuracy * 100).toFixed(2) : '0.00' }}%</span>
              </el-form-item>
              <el-form-item label="源数据地址：">
                <span>{{ props.row.source_path }}</span>
              </el-form-item>
              <el-form-item label="输出地址：">
                <span>{{ props.row.destination_path }}</span>
              </el-form-item>
            </el-form>
          </template>
        </el-table-column>
        <el-table-column
          prop="name"
          label="名称"
          width="200"
          sortable>
        </el-table-column>
        <el-table-column
          prop="annotated"
          label="已标注"
          sortable>
        </el-table-column>
        <el-table-column
          prop="total"
          label="总数"
          sortable>
        </el-table-column>
        <el-table-column
          label="数据类型">
          <template slot-scope="scope">{{ scope.row.data_type | data_type_filter }}</template>
        </el-table-column>
        <el-table-column
          label="标注类型">
          <template slot-scope="scope">{{ scope.row.type | annotation_type_filter }}</template>
        </el-table-column>
        <el-table-column
          prop="updated_at"
          :formatter="updateDateFormat"
          label="更新时间"
          sortable>
        </el-table-column>
        <el-table-column
          label="操作"
          width="300">
          <template slot-scope="scope">
            <div class="check_box">
              <el-button @click="goToAnnotatioDetail(scope.row)" type="success" size="small">详情</el-button>
              <el-button @click="openEditAnnotation(scope.row)" type="primary" size="small">编辑</el-button>
              <el-button @click="deleteAnnotation(scope.row)" type="danger" size="small">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="annotationCount">
      <el-pagination
        background
        layout="total, prev, pager, next"
        :page-size="pageSize"
        :total="annotationCount"
        :currentPage="curPage"
        @current-change="handleCurrentChange">
      </el-pagination>
    </div>

    <!-- dialogs -->
    <create-manual-annotation
      ref="annotationDialog"
      :editType="editType"
      :currentItem="currentItem"
      @close="closeDialog"
      @create="checkStatus">
    </create-manual-annotation>
  </div>
</template>

<script src="./index.js"></script>
<style lang="scss">
@import './index.scss';
</style>

