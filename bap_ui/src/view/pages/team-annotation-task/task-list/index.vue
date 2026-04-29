<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-01-07 12:57:43
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-02-24 16:12:09
-->

<template>
  <div class="tag_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">协作标注任务列表<span class="gray"> · {{taggroupCount}}</span></div>
      </div>

      <el-input @change="reset" @keyup.enter.native="search" v-model="searchInput" prefix-icon="el-icon-search" placeholder="搜索协作标注任务名称" class="search" size="small" />
    </div>

    <!-- 任务列表 -->
    <div class="table_list">
      <el-table class="table_module" :data="taggroups" :empty-text="emptyText" style="width: 100%">
        <el-table-column prop="name" label="任务名称" >
        </el-table-column>
        <el-table-column prop="workspace_name" label="工作区名称" >
        </el-table-column>
        <el-table-column prop="manager" label="负责人" >
        </el-table-column>
        <el-table-column prop="workers_name" label="协作人员" >
        </el-table-column>
        <el-table-column prop="updated_at" :formatter="updateDateFormat" label="创建时间" sortable >
        </el-table-column>
        <el-table-column label="操作" width="100" >
          <template slot-scope="scope">
            <div class="check_box">
              <el-button @click="openTaskDetail(scope.row)" type="primary" size="mini" v-permission:DataWorkSpaceList="'annotation.query'">详情</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
      <!-- </div> -->

    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="taggroupCount">
      <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="taggroupCount" :currentPage="curPage" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>

