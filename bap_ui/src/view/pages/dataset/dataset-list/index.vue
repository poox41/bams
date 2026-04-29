<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-27 10:41:52
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-22 10:23:57
-->
<template>
  <div class="dataset_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">数据集列表<span class="gray"> · {{datasetCount}}</span></div>
        <div class="createBtn" @click="openCreDataset"  v-permission:DatasetList="'dataset.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>

      <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索数据集名称" class="search" size="small" />
    </div>

    <!-- 数据集列表 -->
    <div class="table_list" v-if="datasetCount">
      <div v-for="(item,index) in datasets" :key="index" class="table_module">
        <div class="table_header">
          <div class="table_name">
            <i class="iconfont icon-chucun"></i>
            <span>{{item.dataset_name}}</span>
          </div>
          <div class="operator">
            <span @click="addVersion(item.dataset_name)" v-permission:DatasetList="'dataset.manage'">新增版本</span>
            <span @click="goAll(item.dataset_name)" v-permission:DatasetList="'dataset.query'">全部版本</span>
            <span @click="deleteConfirm(item.dataset_name)" v-permission:DatasetList="'dataset.manage'">删除</span>
          </div>
        </div>
        <el-table :data="item.version_datas" :empty-text="emptyText" style="width: 100%">
          <el-table-column show-overflow-tooltip v-for="i in columns" :key="i.key" :prop="i.key" :label="i.name" :sortable="i.sortable" :formatter="i.formatter" align="center">
          </el-table-column>
          <el-table-column label="操作" width="200" align="center">
            <template slot-scope="scope">
              <div class="check_box">
                <el-button @click="openEditDataset(scope.row,item.version_datas)" type="primary" size="mini" v-permission:DatasetList="'dataset.query'">详情</el-button>
                <el-button @click="deleteVersion(scope.row,item.version_datas)" type="danger" size="mini" v-permission:DatasetList="'dataset.manage'">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>

    </div>
    <Empty text="暂无数据集" v-else />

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
