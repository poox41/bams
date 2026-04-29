<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-15 14:16:47
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-06 10:11:44
-->

<template>
  <div class="tag_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">角色管理列表<span class="gray"> · {{taggroupCount}}</span></div>
        <div class="createBtn" @click="openCreRole">
          <i class="iconfont icon-add"></i>
        </div>
      </div>

      <el-input @change="reset" @keyup.enter.native="search(1)" maxlength="45" clearable v-model="searchInput" prefix-icon="el-icon-search" placeholder="搜索角色名称" class="search" size="small" />
    </div>

    <!-- 标签组列表 -->
    <div class="table_list">
      <el-table class="table_module" :data="roles" :empty-text="emptyText" style="width: 100%" @sort-change="changeTableSort">
        <el-table-column :show-overflow-tooltip="true" prop="id" label="角色编号" sortable>
        </el-table-column>
        <el-table-column :show-overflow-tooltip="true" prop="role_name" label="角色名称">
        </el-table-column>
        <el-table-column :show-overflow-tooltip="true" prop="is_available" label="角色状态" :formatter="statusFormat">
        </el-table-column>
        <el-table-column label="操作" width="300">
          <template slot-scope="scope">
            <div class="check_box">
              <el-button @click="openEditRole(scope.row)" type="primary" size="mini" :disabled="(scope.row.id==1)?true:false">编辑</el-button>
              <el-button @click="deleteConfirm(scope.row)" type="danger" size="mini" :disabled="(scope.row.id==1||scope.row.id==2)?true:false">删除</el-button>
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
    <!-- dialogs -->
    <create-role ref="child" :rolePermission="rolePermission" :roleDetail='roleDetail' :taggroup='currentTaggroup' :creTagVisible="creRole" :editType="editType" @closeDialog="closeCreRole" @createRole="createRole" @editRole="editRole">
    </create-role>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
