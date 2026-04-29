<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-17 16:23:42
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-13 10:07:11
-->
<template>
  <div class="space_manage_box">
    <!-- 租户列表 -->
    <div class="user_list">
      <div class="head-form">
        <div class="title">
          <div class="text">租户管理列表<span class="gray"> · {{spaceTotal}}</span></div>
          <div class="createBtn">
            <svg @click="openSpaceDialog">
              <use xlink:href="#icon_add"></use>
            </svg>
          </div>
        </div>
        <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索租户简称" class="search" size="small" />
      </div>
      <div class="table_list table_list_space">
        <el-table :data="spaceList" :empty-text="emptyText" style="width: 100%">
          <el-table-column prop="name" label="租户">
          </el-table-column>
          <el-table-column label="简称" prop="short_name">
          </el-table-column>
          <el-table-column label="项目组数量" prop="space_counts">
          </el-table-column>
          <el-table-column show-overflow-tooltip prop="created_at" label="创建时间" :formatter="createDateFormat" sortable>
          </el-table-column>
          <el-table-column label="描述" prop="description">
          </el-table-column>
          <el-table-column label="操作" width="340">
            <template slot-scope="scope">
              <!-- <el-button @click="addSpaceDialog(scope.row)" type="primary" size="small">新增成员</el-button> -->
              <el-button @click="goDetail(scope.row)" type="primary" size="small">详情</el-button>
              <!-- <el-button @click="editSpaceDialog(scope.row)" type="primary" style="background:rgba(0, 0, 0, 0.65)" size="small">编辑</el-button> -->
              <el-button @click="deleteSpace(scope.row)" :disabled="scope.row.short_name === 'defaultorganization'" type="danger" size="small">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <!-- 分页器 -->
      <div class="pagination" v-show="spaceTotal">
        <el-pagination background layout="total, prev, pager, next" :page-size="limit" :total="spaceTotal" :currentPage="curPage" @current-change="handleCurrentChange">
        </el-pagination>
      </div>
    </div>
    <!-- space dialogs -->
    <create-tenant ref="spaceDialog" :editType="editType" :spaceData="curSpaceItem" @create="checkSpaceStatus" @close="closeDialog">
    </create-tenant>
  </div>
</template>

<script src='./index.js'></script>

<style lang="scss">
@import './index.scss';
</style>
