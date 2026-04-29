<template>
  <div class="project_detail_box">
    <!-- 项目详情介绍 -->
    <div class="project-detail-info">
      <div class="left_box" v-if="project">
        <ul class="title_box">
          <li class="title">
            <div class="prject_name" @click="goBack">{{ project.name }}</div>
          </li>
          <li class="date">{{project.owner_name}} · 最新编辑于 {{ project.updated_at | unix_date }}</li>
        </ul>
      </div>
      <div class="right_box">
        <el-button
        size="mini"
        type="primary"
        icon="el-icon-plus"
        @click="openCreateTrain">新建训练</el-button>
      </div>
    </div>

    <!-- tab标签切换 -->
    <div class="manage_box">
      <el-tabs
        class="project-detail-tabs"
        v-model="activeName">
        <el-tab-pane label="训练" name="train">
        </el-tab-pane>
        <el-tab-pane label="时间线" name="timeline">
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 训练模块 -->
    <div class="train-container" v-show="activeName === 'train'">
      <!-- table -->
      <div class="table-wrapper">
        <el-table
        :data="currentPageData"
        :empty-text="emptyText"
        class="train-table">
        <el-table-column type="expand">
          <template slot-scope="props">
            <el-form label-position="left" inline class="table_expand_box">
              <el-form-item label="算法名称：" v-if="props.row.algorithm_version.code_dir">
                <span>{{ getAlgorName(props.row.algorithm_version.code_dir)}}-{{props.row.algorithm_version.version_tag}}</span>
              </el-form-item>
              <el-form-item label="算法框架：">
                <span>{{ props.row.framework.name }}</span>
              </el-form-item>
              <el-form-item label="数据集：">
                <span>{{ props.row.dataset.name }}</span>
              </el-form-item>
              <el-form-item label="GPU共享：">
                <span>{{ props.row.gpu_share }}</span>
              </el-form-item>
              <el-form-item label="资源配置：">
                <span>CPU: {{ props.row.container_configuration.cpu }} /核</span>
                <span>GPU: {{ props.row.container_configuration.gpu }} /张</span>
                <span>MEMORY: {{ props.row.container_configuration.memory }} /G</span>
              </el-form-item>
              <el-form-item label="节点数量：">
                <span>{{ props.row.container_number }}</span>
              </el-form-item>
            </el-form>
          </template>
        </el-table-column>
          <el-table-column
            prop="name"
            label="训练名称"
            sortable>
          </el-table-column>
          <el-table-column
            prop="assess_time_list"
            :formatter="totalTimeFormat"
            label="总时长"
            sortable>
          </el-table-column>
          <el-table-column
            label="运行状态">
            <template slot-scope="scope">
              <span
                v-if="scope.row.running_status === 'failed' || scope.row.running_status === 'insufficient'"
                class="warning-text">
                {{ scope.row.running_status | train_status }}
              </span>
              <span v-else>
                {{ scope.row.running_status | train_status }}
              </span>
            </template>
          </el-table-column>
          <el-table-column
            label="优先级"
            sortable>
            <template slot-scope="scope">
              <span v-if="scope.row.priority_name === 'dap-low-priority'">low-priority</span>
              <span v-else>high-priority</span>
              <el-tooltip
                class="item"
                effect="dark"
                content="提升优先级"
                placement="top">
                <i
                  v-if="scope.row.running_status === 'pending' && scope.row.priority_name === 'dap-low-priority'"
                  class="iconfont icon-tisheng"
                  @click="updatePriority(scope.row)">
                </i>
              </el-tooltip>
            </template>
          </el-table-column>
          <el-table-column
            label="精确率">
            <template slot-scope="scope">{{ scope.row.model_precision | to_fixed_two  }}</template>
          </el-table-column>
          <el-table-column
            label="准确率">
            <template slot-scope="scope">{{ scope.row.model_accuracy | to_fixed_two }}</template>
          </el-table-column>
          <el-table-column
            label="操作"
            width="300px">
            <template slot-scope="scope">
              <el-button
                v-if="scope.row.running_status === 'ready' || scope.row.running_status === 'stopping'"
                :disabled="scope.row.running_status === 'stopping'"
                size="mini"
                icon="el-icon-caret-right"
                type="warning"
                @click="updateTrain(scope.row, scope.$index)">
                运行
              </el-button>
              <el-button
                v-if="scope.row.running_status === 'completed' || scope.row.running_status === 'failed'"
                size="mini"
                icon="el-icon-document"
                type="warning"
                @click="openResult(scope.row, scope.$index, 'result')">
                查看
              </el-button>
              <el-button
                v-if="scope.row.running_status === 'running' || scope.row.running_status === 'creating'"
                size="mini"
                icon="el-icon-close"
                type="info"
                @click="updateTrain(scope.row, scope.$index)">
                停止
              </el-button>
              <el-button
                v-if="scope.row.running_status === 'failed'"
                size="mini"
                icon="el-icon-refresh"
                @click="updateTrain(scope.row, scope.$index)">
                重启
              </el-button>
              <el-button
                v-if="scope.row.running_status === 'running'"
                size="mini"
                icon="el-icon-view"
                type="primary"
                @click="openResult(scope.row, scope.$index, 'watching')">
                监控
              </el-button>
              <el-button
                v-if="scope.row.running_status !== 'running' && scope.row.running_status !== 'stopping' && scope.row.running_status !== 'creating'"
                size="mini"
                icon="el-icon-delete"
                type="danger"
                @click="deleteTrain(scope.row, scope.$index)">
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <!-- 分页器 -->
      <div class="pagination" v-show="trainsCount">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :page-size="pageSize"
          :total="trainsCount"
          :currentPage="curPage"
          @current-change="handleCurrentChange">
        </el-pagination>
      </div>
    </div>

    <!-- 时间线模块 -->
    <div class="timeline-container" v-show="activeName === 'timeline'">
      <div class="timeline_box">
        <div class="timeline-wrapper">
          <el-steps direction="vertical">
            <el-step
              v-for="(item,index) in timeLineData"
              :key="index"
              :title="item.content"
              :description="item.time"
              :icon="item.status === 'success' ? 'el-icon-success' : 'el-icon-error'">
            </el-step>
          </el-steps>
        </div>
      </div>
    </div>

    <!-- dialogs -->
    <create-train
      ref="trainDialog"
      :configData="popupData"
      @create="createTrail">
    </create-train>
  </div>
</template>

<script src="./index.js"></script>

<style lang="scss">
@import './index.scss';
</style>
