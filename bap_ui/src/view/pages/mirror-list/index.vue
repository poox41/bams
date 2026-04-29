<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-03-19 16:24:40
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-19 14:39:13
-->
<template>
  <div class="serving_list_box">
    <!-- 标题栏 -->
    <div class="head-form">
      <div class="title_box">
        <div class="text">模型镜像列表<span class="gray"> · {{totalCount}}</span></div>
        <div class="createBtn" @click="openCreateServing" v-permission:MirrorList="'modelMirror.manage'">
          <!-- <div class="createBtn" @click="openCreateServing"  v-permission:ServingList="'create'"> -->
          <i class="iconfont icon-add"></i>
        </div>
      </div>
      <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索打包任务名称" class="search" size="small" />
    </div>
    <!-- 算法列表 -->
    <div class="table_list">
      <el-table :data="dataList" :empty-text="emptyText" style="width: 100%">

        <el-table-column prop="name" label="打包任务名称">
        </el-table-column>
        <el-table-column prop="image_name" label="镜像名称">
        </el-table-column>
        <el-table-column prop="image_version" label="镜像版本">
        </el-table-column>
        <el-table-column prop="registry_url" label="仓库地址">
        </el-table-column>
        <el-table-column prop="status" label="任务状态" width="130">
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
        <!-- <el-table-column prop="description" label="简介">
        </el-table-column> -->
        <el-table-column prop="username" label="创建人">
        </el-table-column>
        <el-table-column prop="created_at" :formatter="createDateFormat" label="创建时间" sortable>
        </el-table-column>
        <el-table-column label="操作" width="300">
          <template slot-scope="scope">
            <div class="check_box">
              <el-button @click="goToServingDetail(scope.row.id)" type="primary" size="mini" v-permission:MirrorList="'modelMirror.query'">详情</el-button>
              <el-button @click="goToSetting(scope.row)" type="primary" size="mini" v-if="settingShow(scope.row)" class="btn-item-operate" v-permission:MirrorList="'modelMirror.manage'">配置</el-button>
              <el-button @click="stopTrain(scope.row)" type="primary" size="mini" v-if="stopShow(scope.row)" class="btn-item-operate" v-permission:MirrorList="'modelMirror.manage'">终止</el-button>
              <el-button @click="cancelTrain(scope.row)" type="primary" size="mini" v-if="waitingShow(scope.row)" class="btn-item-operate" v-permission:MirrorList="'modelMirror.manage'">取消排队</el-button>
              <!-- <el-button @click="restartTrain(scope.row)" type="primary" size="mini" v-if="restartShow(scope.row)" class="btn-item-operate" v-permission:MirrorList="'modelMirror.manage'">重启</el-button> -->
              <el-button @click="deleteConfirm(scope.row)" type="danger" size="mini" v-if="deleteShow(scope.row)" v-permission:MirrorList="'modelMirror.manage'">删除</el-button>
              <!-- <el-button @click="deleteConfirm(scope.row)" type="danger" size="small" :disabled="scope.row.status==='WAITING' || scope.row.status === 'CREATING' || scope.row.status === 'PENDING' || scope.row.status === 'RUNNING'" v-permission:MirrorList="'modelMirror.manage'">删除</el-button> -->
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
    <create-mirror ref="servingDialog" :editType="editType" @create="searchData">
    </create-mirror>
    <!-- workbench dialogs -->
    <create-workbench ref="workbenchDialog" @create="createSetting"></create-workbench>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
