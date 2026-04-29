<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-02-18 10:13:25
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-15 14:07:50
-->
<template>
  <div class="algorithm_list_box">
    <!-- 标题栏 -->
    <div class="head-form">
      <div class="title_box">
        <div class="text">项目列表<span class="gray"> · {{dataCount}}</span></div>
        <div class="createBtn" @click="openDialog" v-permission:AlgorithmList="'algorithmProject.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <div class="search-box">
        <el-select v-model="project_type" size="small" @change="searchData">
          <el-option
            v-for="item in projectType"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          >
          </el-option>
        </el-select>
        <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索项目名称" class="search" size="small" />
      </div>
    </div>

    <!-- 算法列表 -->
    <div class="table_list">
      <el-table :data="list" :empty-text="emptyText" style="width: 100%;">
        <el-table-column prop="name" label="项目名称">
        </el-table-column>
        <el-table-column prop="framework_name" label="AI框架">
        </el-table-column>
        <el-table-column label="项目类型">
          <template slot-scope="scope">
            <span>{{ scope.row.project_type | project_type_filter }} </span>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="简介">
        </el-table-column>
        <el-table-column prop="created_at" :formatter="createDateFormat" label="创建时间" sortable>
        </el-table-column>
        <el-table-column prop="username" label="创建人">
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template slot-scope="scope">
            <div class="check_box">
              <el-button @click="goDetailPage(scope.row)" type="primary" size="small" v-permission:AlgorithmList="'algorithmProject.manage'">详情</el-button>
              <!-- <el-button @click="editDialog(scope.row)" type="primary" size="small" v-permission:AlgorithmList="'algorithmProject.manage'">编辑</el-button> -->
              <el-button @click="deleteConfirm(scope.row)" type="danger" size="small" v-permission:AlgorithmList="'algorithmProject.manage'">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="dataCount">
      <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="dataCount" :currentPage="curPage" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
    <!-- dialogs -->
    <create-algorithm ref="algorithmDialog" @close="closeDialog" @create="create"></create-algorithm>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
