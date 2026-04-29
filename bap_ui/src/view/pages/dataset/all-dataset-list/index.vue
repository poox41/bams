<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-27 10:41:52
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-22 10:23:43
-->
<template>
  <div class="dataset_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">{{$route.params.breadLabel}}<span class="gray"> · {{datasetCount}}</span></div>
        <div class="createBtn" @click="openCreDataset"  v-permission:DatasetList="'dataset.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>

      <el-button size="small" @click="deleteConfirm($route.params.breadLabel)" v-permission:DatasetList="'dataset.manage'">删除数据集</el-button>

    </div>

    <!-- 数据集列表 -->
    <div class="table_list">
      <div class="table_module">
        <div class="table_header">
          <div class="table_name">
            <span>版本列表</span>
          </div>
          <div class="">
            <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索数据集版本" class="search" size="small" />
          </div>
        </div>
        <el-table :data="datasets" :empty-text="emptyText" style="width: 100%">
          <el-table-column show-overflow-tooltip v-for="i in columns" :key="i.key" :prop="i.key" :label="i.name" :sortable="i.sortable" :formatter="i.formatter" >
          </el-table-column>
          <el-table-column label="操作" width="200" >
            <template slot-scope="scope">
              <div class="check_box">
                <el-button @click="openEditDataset(scope.row,datasets)" type="primary" size="mini" v-permission:DatasetList="'dataset.query'">详情</el-button>
                <el-button @click="deleteVersion(scope.row,datasets)" type="danger" size="mini" v-permission:DatasetList="'dataset.manage'">删除</el-button>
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
    <create-dataset :creDatVisible="creDatShow" :editType="editType" :datasetName="datasetName" :dataset="currentDataset" @closeDialog="closeCreDataset" @createDat="createDataset" @editDat="editDataset">
    </create-dataset>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
