<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-17 16:23:42
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-06 10:21:47
-->
<template>
  <div class="usermanage_boxs">
    <!-- 用户列表 -->
    <div class="head-form">
      <div class="title_box">
        <div class="text">成员管理列表<span class="gray"> · {{userTotal}}</span></div>
        <!-- <div class="createBtn">
          <svg @click="openUserDialog">
            <use xlink:href="#icon_add"></use>
          </svg>
        </div> -->

      </div>
      <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索成员名称" class="search" size="small" />

    </div>
    <div class="table_list">
      <el-table :data="userList" :empty-text="emptyText" style="width: 100%">
        <el-table-column prop="username" label="成员名称">
        </el-table-column>
        <el-table-column prop="role_name" label="角色">
        </el-table-column>
        <el-table-column label="操作" width="300">
          <template slot-scope="scope">
            <el-button @click="editUserDialog(scope.row)" type="primary" size="small" v-permission:MembersManagement="'member.manage'">编辑</el-button>
            <el-button @click="deleteUser(scope.row)" type="danger" size="small" v-permission:MembersManagement="'member.manage'">移除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    <!-- 分页器 -->
    <div class="pagination" v-show="userTotal">
      <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="userTotal" :currentPage="curPage" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
    <!-- username dialogs -->
    <edit-member ref="usernameDialog" :usernameData="curUserItem" @editData="editData" @close="closeDialog">
    </edit-member>
  </div>
</template>

<script src='./index.js'></script>

<style lang="scss">
@import './index.scss';
</style>
