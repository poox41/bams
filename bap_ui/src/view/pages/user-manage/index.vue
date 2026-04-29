<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-17 16:23:42
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-11 16:43:14
-->
<template>
  <div class="usermanage_box">
    <!-- 用户列表 -->
    <div class="user_list">
      <div class="head-form">
        <div class="title">
          <div class="text">用户管理列表<span class="gray"> · {{userTotal}}</span></div>
          <div class="createBtn">
            <svg @click="openUserDialog">
              <use xlink:href="#icon_add"></use>
            </svg>
          </div>

        </div>
        <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索用户名" class="search" size="small" />
      </div>

      <div class="table_list">
        <el-table :data="userList" :empty-text="emptyText" style="width: 100%">
          <el-table-column prop="username" label="用户名" width="200" sortable>
          </el-table-column>
          <el-table-column prop="email" label="邮箱">
          </el-table-column>
          <el-table-column prop="updated_at" :formatter="updateDateFormat" label="更新时间" sortable>
          </el-table-column>
          <el-table-column prop="platform_name" label="管理组" sortable>
          </el-table-column>
          <el-table-column label="操作" width="300">
            <template slot-scope="scope">
              <el-button @click="editUserDialog(scope.row)" type="primary" size="small" :disabled="isSelf(scope.row.username)">编辑</el-button>
              <el-button @click="deleteUser(scope.row)" v-show="!qiankun" type="success" size="small" v-if="scope.row.is_frozen" :disabled="isSelf(scope.row.username)">启用</el-button>
              <el-button @click="deleteUser(scope.row)" v-show="!qiankun" type="danger" size="small" v-else :disabled="isSelf(scope.row.username)">禁用</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <!-- 分页器 -->
      <div class="pagination" v-show="userTotal">
        <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="userTotal" :currentPage="curPage" @current-change="handleCurrentChange">
        </el-pagination>
      </div>
    </div>
    <!-- username dialogs -->
    <create-username ref="usernameDialog" :editType="editType" :ranks="ranks" :usernameData="curUserItem" @create="checkUserStatus" @close="closeDialog">
    </create-username>
  </div>
</template>

<script src='./index.js'></script>

<style lang="scss">
@import './index.scss';
</style>
