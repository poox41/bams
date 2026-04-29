<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-17 16:23:42
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-15 11:07:30
-->
<template>
  <div class="project_list_container dataspace_list_box">
    <!-- 标题栏 -->
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">模型训练任务<span class="gray"> · {{projectCount}}</span></div>
        <div class="createBtn" @click="openCreProject"  v-permission:ProjectList="'trainTask.manage'">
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
        <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索训练任务名称" class="search" size="small" />
      </div>
    </div>
    <!-- 项目列表 -->
    <div class="table_list">
      <el-table
        :data="projects"
        :empty-text="emptyText"
        style="width: 100%">
        <el-table-column
          prop="name"
          label="训练任务名称">
        </el-table-column>
        <el-table-column
          label="项目名称">
          <template slot-scope="scope">
            <span>{{ scope.row.algorithm && scope.row.algorithm.name || '-' }} </span>
          </template>
        </el-table-column>
        <el-table-column
          label="项目类型">
          <template slot-scope="scope">
            <span>{{ scope.row.algorithm && scope.row.algorithm.project_type | project_type_filter }} </span>
          </template>
        </el-table-column>
        <el-table-column
          label="训练状态"
          width="130"
          >
          <template slot-scope="scope">
            <p class="status-algorithm">
              <i class="newiconfont icon-Dot-01 icon-running icon-item" :class="{'icon-warning': scope.row.running_status === 'PENDING','icon-error': scope.row.running_status === 'FAILED','icon-stop': scope.row.running_status === 'STOP' || scope.row.running_status === 'WAITING', 'icon-success': scope.row.running_status === 'SUCCESS'}"></i>
              <span>{{ scope.row.running_status | train_status_filter }} </span>
              <el-tooltip placement="top" :key="scope.row.id" :disabled="scope.row.running_status !== 'FAILED'" effect="dark" :content="scope.row.train_msg || '-'">
                <i v-if="scope.row.running_status  === 'FAILED'" class="newiconfont icon-Info icon-failed"></i>
              </el-tooltip>
            </p>
          </template>
        </el-table-column>
        <el-table-column
          prop="description"
          label="描述"
          sortable>
        </el-table-column>
        <el-table-column
          width="180"
          prop="created_at"
          label="创建时间"
          sortable
        >
          <template slot-scope="scope">
            <span>{{ scope.row.created_at | unix_date }}</span>
          </template>
        </el-table-column>
        <el-table-column
          label="操作"
          width="300">
          <template slot-scope="scope">
            <div class="check_box">
              <el-button @click="goToProjectDetail(scope.row.id)" type="primary" size="mini" v-permission:ProjectList="'trainTask.manage'">详情</el-button>
              <el-button @click="goToSetting(scope.row)" type="primary" size="mini" v-if="settingShow(scope.row)" class="btn-item-operate" v-permission:ProjectList="'trainTask.manage'">配置</el-button>
              <el-button @click="stopTrain(scope.row)" type="primary" size="mini" v-if="stopShow(scope.row)" class="btn-item-operate" v-permission:ProjectList="'trainTask.manage'">终止</el-button>
              <el-button @click="cancelTrain(scope.row)" type="primary" size="mini" v-if="waitingShow(scope.row)" class="btn-item-operate" v-permission:ProjectList="'trainTask.manage'">取消排队</el-button>
              <el-button @click="deleteConfirm(scope.row)" type="danger" size="mini"  v-if="deleteShow(scope.row)" v-permission:ProjectList="'trainTask.manage'">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="projectCount">
      <el-pagination
        background
        layout="total, prev, pager, next"
        :page-size="limit"
        :total="projectCount"
        :currentPage="page"
        @current-change="handleCurrentChange">
      </el-pagination>
    </div>

    <!-- dialogs -->
    <create-project
      v-if="isCreateShow"
      :editType="editType"
      @closeDialog="closeOperateDialog"
    >
    </create-project>
    <!-- workbench dialogs -->
    <create-workbench ref="workbenchDialog" @create="createSetting"></create-workbench>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
