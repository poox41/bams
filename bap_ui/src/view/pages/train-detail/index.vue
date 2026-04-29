<template>
  <div class="real_train_detial_wrapper">
    <!-- 训练详情基本信息 -->
    <div class="head">
      <div class="title">
        <div class="prject_name">{{ train.name }}</div>
      </div>
      <div class="right_box">
        <ul class="button_list">
          <div class="task_status">
            <span>任务状态：</span>
            <i class="newiconfont icon-Dot-01" :class="statusIcon"></i>
            <span class="result">{{train.running_status | train_status_filter}}</span>
          </div>
          <div v-permission:ProjectList="'trainTask.manage'">
            <li class="item close_config" @click="cancelTrain" v-if="train.running_status ==='WAITING'">
              <svg>
                <use xlink:href="#icon_workbench_red"></use>
              </svg>取消排队
            </li>
            <li class="item close_config" @click="stopTrain" v-if="train.running_status ==='PENDING' || train.running_status ==='RUNNING' || train.running_status ==='CREATING'">
              <svg>
                <use xlink:href="#icon_workbench_red"></use>
              </svg>终止服务
            </li>
            <li class="item close_config" @click="deleteConfirm" v-if="train.running_status==='READY' || train.running_status === 'CANCEL' || train.running_status === 'FAILED' || train.running_status === 'SUCCESS'  || train.running_status === 'STOP'">
              <svg>
                <use xlink:href="#icon_workbench_red"></use>
              </svg>删除
            </li>
            <li class="item set_config" @click="goToSetting" v-if="train.running_status==='READY'">
              <svg>
                <use xlink:href="#icon_config"></use>
              </svg>配置
            </li>
          </div>

        </ul>

      </div>
    </div>
    <div class="train_detail_info">
      <!-- <div class="left_box"> -->

      <!-- <div class="date">创建于 {{ train.created_at | unix_date }}</div>
        <ul class="work_config">
          <li class="item">数据集目录<span class="gray"> /workspace/dataset</span>
            <el-tooltip placement="right" effect="dark">
              <div slot="content">容器内的默认数据集目录为 /workspace/dataset + 数据集文件夹名称</div>
              <i class="el-icon-info"></i>
            </el-tooltip>
          </li>
          <li class="item">代码目录<span class="gray"> /workspace/code</span>
            <el-tooltip placement="right" effect="dark">
              <div slot="content">容器内的默认代码目录为 /workspace/code</div>
              <i class="el-icon-info"></i>
            </el-tooltip>
          </li>
          <li class="item">输出结果目录<span class="gray"> /workspace/result</span>
            <el-tooltip placement="right" effect="dark">
              <div slot="content">容器内的默认输出结果目录为 /workspace/result,<br />请勿修改默认输出结果目录。</div>
              <i class="el-icon-info"></i>
            </el-tooltip>
          </li>
        </ul>
        <ul class="select_list">
          <li class="item">{{ train.framework.name }}</li>
          <li class="item dataset">{{ train.dataset.name }}</li>
          <li class="item container">CPU: {{ trainConfig.cpu }} / 核</li>
          <li class="item container">GPU: {{ trainConfig.gpu }} / 张</li>
          <li class="item container">MEMORY: {{ trainConfig.memory }} / G</li>
          <li class="item container">WORKER: {{train.container_number}} / slave</li> -->
      <!-- </ul>
        <ul class="select_list">
          <li class="item">准确度: {{ train.model_accuracy  | to_fixed_two}}</li>
          <li class="item">精确度: {{ train.model_precision | to_fixed_two}}</li>
          <li class="item">运行时长: {{ train.running_time}}s</li>
        </ul>  -->
      <!-- </div> -->
      <div class="left_box">
        <div class="tips">基本信息</div>
        <el-row :gutter="24">
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">服务名称</p>
              <span class="text">{{train.name}}</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">AI框架</p>
              <span class="text">{{train.framework && train.framework.name}}</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">创建时间</p>
              <span class="text">{{train.created_at | unix_date}}</span>
            </div>
          </el-col>
        </el-row>
        <el-row :gutter="24">
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">数据集目录</p>
              <span class="text dir">{{train.dataset_file_path}}</span>
              <el-tooltip :content="train.dataset_file_path" v-if="train.dataset_file_path">
                <div slot="content">容器内的默认数据集目录为 /workspace/dataset + 数据集文件夹名称</div>
                <i class="el-icon-info"></i>
              </el-tooltip>

            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">代码目录</p>
              <span class="text dir">{{train.code_file_path}}</span>
              <el-tooltip :content="train.code_file_path" v-if="train.code_file_path">
                <div slot="content">容器内的默认代码目录为 /workspace/code</div>
                <i class="el-icon-info"></i>
              </el-tooltip>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">输出结果目录</p>
              <span class="text dir">{{train.output_result_path}}</span>
              <el-tooltip :content="train.output_result_path" v-if="train.output_result_path">
                <div slot="content">容器内的默认输出结果目录为 /workspace/result,<br />请勿修改默认输出结果目录。</div>
                <i class="el-icon-info"></i>
              </el-tooltip>
            </div>
          </el-col>
        </el-row>

        <el-row :gutter="24">
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">准确度</p>
              <span class="text">{{train.model_accuracy  | to_fixed_two}}</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">精确度</p>
              <span class="text">{{train.model_precision | to_fixed_two}}</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">运行时长</p>
              <span class="text">{{train.running_time }}s</span>
            </div>
          </el-col>
        </el-row>
        <el-row :gutter="24">
          <el-col :span="24">
            <div class="grid-content">
              <p class="label">资源</p>
              <ul class="select_list" v-if="train.container_resource_json && train.container_resource_json.cpu">
                <li class="item config">CPU: {{ train.container_resource_json && train.container_resource_json.cpu }} 核</li>
                <li class="item config">GPU: {{ train.container_resource_json && train.container_resource_json.gpu }} 张</li>
                <li class="item config">MEMORY: {{ train.container_resource_json && train.container_resource_json.memory }} G</li>
              </ul>
            </div>
          </el-col>
        </el-row>
      </div>

    </div>

    <!-- tab标签切换 -->
    <!-- <div class="manage_box" v-if="tensorboardUrl">
      <el-tabs
        class="train-detail-tabs"
        v-model="activeName">
        <el-tab-pane label="监控详情" name="watching">
        </el-tab-pane>
        <el-tab-pane label="模型评估" name="tensorboard">
        </el-tab-pane>
        <el-tab-pane label="模型下载" name="result">
        </el-tab-pane>
        <el-tab-pane label="训练日志" name="log">
        </el-tab-pane>
        <el-tab-pane label="操作记录" name="record">
        </el-tab-pane>
      </el-tabs>
    </div> -->
    <!-- tab标签切换 -->
    <div class="manage_box">
      <el-tabs class="train-detail-tabs" @tab-click="handleClick" v-model="activeName">
        <el-tab-pane label="监控详情" name="watching">
        </el-tab-pane>
        <el-tab-pane label="模型下载" name="result">
        </el-tab-pane>
        <el-tab-pane label="训练日志" name="log">
        </el-tab-pane>
        <!-- <el-tab-pane label="操作记录" name="record">
        </el-tab-pane> -->
      </el-tabs>
    </div>

    <!-- 监控详情模块 -->
    <div class="watching-detail-container" v-show="activeName === 'watching'">
      <!-- 概览 -->
      <ul class="card_list_box">
        <li class="card_list_item">
          <dx-line-chart-card :cardTitle="'CPU使用率'" :data="cpuData" :scale="cpuScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list_item">
          <dx-line-chart-card :cardTitle="'GPU使用率'" :data="gpuUsedData" :scale="gpuUsedScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list_item">
          <dx-line-chart-card :cardTitle="'内存使用率'" :data="memoryData" :scale="memoryScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list_item">
          <dx-line-chart-card :cardTitle="'GPU显存'" :data="gpuMemoryData" :scale="gpuMemoryScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list_item">
          <dx-line-chart-card :cardTitle="'训练任务'" :data="workerCountData" :scale="workerCountScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list_item">
          <dx-multi-line-chart-card :cardTitle="'网络(Mbps)'" :data="networkData" :scale="networkScale">
          </dx-multi-line-chart-card>
        </li>
        <!-- GPU -->
        <li class="card_list_item" v-show="trainConfig.gpu > 0" v-for="(item, index) in gpuGroupData" :key="index">
          <dx-multi-line-chart-card :cardTitle="item.name" :data="item" :scale="gpuGroupScale">
          </dx-multi-line-chart-card>
        </li>
      </ul>
    </div>

    <!-- Tensorboard iframe -->
    <div class="tensorboard-iframe" v-show="activeName === 'tensorboard'">
      <iframe ref="tenserboardIframe" :src="tensorboardUrl" width="100%" height="700px">
      </iframe>
    </div>

    <!-- 操作记录模块 -->
    <div class="timeline-container" v-show="activeName === 'record'">
      <div class="timeline_box">
        <div class="timeline-wrapper" :style="{ 'height': timeLineHeight + 'px'}">
          <el-steps direction="vertical">
            <el-step v-for="(item,index) in timeLineData" :key="index" :title="item.content" :description="item.time" :icon="item.status === 'success' ? 'el-icon-success' : 'el-icon-error'">
            </el-step>
          </el-steps>
        </div>
      </div>
    </div>

    <!-- 模型下载 -->
    <div class="train-result-container" v-show="activeName === 'result'">
      <div class="container_box">
        <div class="result" v-if="hasResult">
          <div class="result_content">
            <div class="result_header">
              <span class="count">共{{ fileCount }}个文件</span>
              <div class="download_all">
              </div>
            </div>
            <div class="result_content_list">
              <ul>
                <li v-for="(item, index) in fileList" :key="index">
                  <a :href="item.download_url" download>{{ item.name }}</a>
                </li>
              </ul>
            </div>
          </div>
        </div>
        <div class="no-result" v-if="!hasResult">
          <span class="waitingText">{{resultStatus}}</span>
        </div>
      </div>
    </div>

    <!-- 训练日志 -->
    <div class="train-log-container" v-show="activeName === 'log'">
      <div class="container_box">
        <div class="log">
          <div class="log_header">
            <span class="title">工作节点(worker)</span>
            <div class="selection">
              <el-select size="small" v-model="selectedContainer" placeholder="请选择" @change="changeSelection">
                <el-option v-for="(item, index) in containerList" :key="index" :label="item.container_name" :value="item.container_name">
                </el-option>
              </el-select>
            </div>
          </div>
          <pre class="log" ref="log">
            <div class="log_content" ref="logWrapper">
              {{ logContent }}
            </div>
          </pre>
        </div>
      </div>
    </div>
    <create-workbench ref="workbenchDialog" @create="createSetting"></create-workbench>
  </div>
</template>

<script src="./index.js"></script>

<style lang="scss">
@import './index.scss';
</style>
