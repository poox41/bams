<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-03-19 16:24:40
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-13 17:23:49
-->
<template>
  <div class="serving_list_box">
    <!-- 标题栏 -->
    <div class="head-form">
      <div class="title_box">
        <div class="text">模型服务列表<span class="gray"> · {{totalCount}}</span></div>
        <div class="createBtn" @click="openCreateServing" v-permission:ServingList="'modelServe.manage'">
          <!-- <div class="createBtn" @click="openCreateServing"  v-permission:ServingList="'create'"> -->
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索模型服务名称" class="search" size="small" />
    </div>
    <!-- 算法列表 -->
    <div class="table_list">
      <el-table :data="dataList" :empty-text="emptyText" style="width: 100%">

        <el-table-column prop="name" label="服务名称">
        </el-table-column>
        <el-table-column prop="model_repo" label="模型名称">
          <template slot-scope="scope">
            <span>{{scope.row.model_repo.model_name}}</span>
          </template>
        </el-table-column>
        <el-table-column prop="model_version" label="模型版本">
          <template slot-scope="scope">
            <span>{{scope.row.model_version.model_version}}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="服务状态" width="130">
          <template slot-scope="scope">
            <p class="status-algorithm">
              <i class="newiconfont icon-Dot-01 icon-running icon-item" :class="{'icon-warning': scope.row.status === 'PENDING','icon-error': scope.row.status === 'FAILED','icon-stop': scope.row.status === 'STOP' || scope.row.status === 'WAITING', 'icon-success': scope.row.status === 'SUCCESS'}"></i>
              <span>{{ scope.row.status | train_status_filter }} </span>
              <el-tooltip placement="top" :key="scope.row.id" :disabled="!scope.row.msg" effect="dark" :content="scope.row.msg || '-'">
                <i v-if="scope.row.msg" class="newiconfont icon-Info icon-failed"></i>
              </el-tooltip>
            </p>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="简介">
        </el-table-column>
        <el-table-column prop="username" label="创建人">
        </el-table-column>
        <el-table-column prop="created_at" :formatter="createDateFormat" label="创建时间" sortable>
        </el-table-column>
        <el-table-column label="操作" width="300">
          <template slot-scope="scope">
            <div class="check_box">
              <el-button @click="goToServingDetail(scope.row.id)" type="primary" size="small" v-permission:ServingList="'modelServe.query'">详情</el-button>
              <el-button @click="goToSetting(scope.row)" type="primary" size="mini" v-if="settingShow(scope.row)" class="btn-item-operate" v-permission:ServingList="'modelServe.manage'">配置</el-button>
              <el-button @click="stopTrain(scope.row)" type="primary" size="mini" v-if="stopShow(scope.row)" class="btn-item-operate" v-permission:ServingList="'modelServe.manage'">终止</el-button>
              <el-button @click="cancelTrain(scope.row)" type="primary" size="mini" v-if="waitingShow(scope.row)" class="btn-item-operate" v-permission:ServingList="'modelServe.manage'">取消排队</el-button>
              <el-button @click="restartTrain(scope.row)" type="primary" size="mini" v-if="restartShow(scope.row)" class="btn-item-operate" v-permission:ServingList="'modelServe.manage'">重启</el-button>
              <el-button @click="deleteConfirm(scope.row)" type="danger" size="mini" v-if="deleteShow(scope.row)" v-permission:ServingList="'modelServe.manage'">删除</el-button>
              <!-- <el-button @click="deleteConfirm(scope.row)" type="danger" size="small" :disabled="scope.row.status==='WAITING' || scope.row.status === 'CREATING' || scope.row.status === 'PENDING' || scope.row.status === 'RUNNING'" v-permission:ServingList="'modelServe.manage'">删除</el-button> -->
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="totalCount">
      <el-pagination background layout="total, prev, pager, next" :page-size="limit" :total="totalCount" :currentPage="page" @size-change="handleSizeChange" @current-change="handleCurrentChange">
      </el-pagination>
    </div>

    <!-- dialogs -->
    <create-serving ref="servingDialog" :editType="editType" @create="searchData">
    </create-serving>
    <!-- workbench dialogs -->
    <create-workbench ref="workbenchDialog" @create="createSetting"></create-workbench>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
