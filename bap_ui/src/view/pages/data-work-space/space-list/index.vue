<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-27 10:41:52
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-21 19:13:50
-->
<template>
  <div class="dataspace_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">工作区列表<span class="gray"> · {{datasetCount}}</span></div>
        <div class="createBtn" @click="openCreDataset"  v-permission:DataWorkSpaceList="'workspace.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索工作区名称" class="search" size="small" />
    </div>

    <!-- 数据集列表 -->
    <div class="table_list">
      <div class="table_module">
        <el-table :data="datasets" :empty-text="emptyText" style="width: 100%">
          <el-table-column show-overflow-tooltip v-for="i in columns" :key="i.key" :prop="i.key" :label="i.name" :sortable="i.sortable" :formatter="i.formatter" >
          </el-table-column>
          <el-table-column label="操作" width="200" >
            <template slot-scope="scope">
              <div class="check_box">
                <el-button @click="openEditDataset(scope.row)" type="primary" size="mini" v-permission:DataWorkSpaceList="'annotation.query'">详情</el-button>
                <el-button @click="deleteConfirm(scope.row)" type="danger" size="mini" v-permission:DataWorkSpaceList="'workspace.manage'">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>

    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="datasetCount">
      <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="datasetCount" :currentPage="curPage" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
    <!-- dialogs -->
    <create-work-space :creDatVisible="creDatShow" @closeDialog="closeCreDataset" @createDat="createDataset">
    </create-work-space>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
