<template>
  <div class="serving_detail_wrapper">

    <div class="serving-detail-info">
      <!-- 服务详情基本信息 -->
      <div class="title1">
        <div class="project_name">{{ servingInfo.name }}</div>
        <div class="right_box">
          <ul class="button_list">
            <div class="task_status">
              <span>任务状态：</span>
              <i class="newiconfont icon-Dot-01" :class="statusIcon"></i>
              <span class="result">{{statusName}}</span>
            </div>
            <div v-permission:ServingList="'modelServe.manage'">
              <li class="item close_config" @click="editCommand('CANCEL')" v-if="servingInfo.status ==='WAITING'">
                <svg>
                  <use xlink:href="#icon_workbench_red"></use>
                </svg>取消排队
              </li>
              <li class="item close_config" @click="editCommand('STOP')" v-if="servingInfo.status ==='PENDING' || servingInfo.status ==='RUNNING' || servingInfo.status ==='CREATING'">
                <svg>
                  <use xlink:href="#icon_workbench_red"></use>
                </svg>终止服务
              </li>
              <li class="item set_config" @click="editCommand('WAITING')" v-if="servingInfo.status === 'STOP'">
                <svg>
                  <use xlink:href="#icon_config"></use>
                </svg>重启服务
              </li>
              <li class="item close_config" @click="editCommand('DELETE')" v-if="servingInfo.status==='READY' || servingInfo.status === 'CANCEL' || servingInfo.status === 'FAILED' || servingInfo.status === 'SUCCESS'  || servingInfo.status === 'STOP'">
                <svg>
                  <use xlink:href="#icon_workbench_red"></use>
                </svg>删除
              </li>
              <li class="item set_config" @click="openWorkbenchConfig" v-if="servingInfo.status==='READY'">
                <svg>
                  <use xlink:href="#icon_config"></use>
                </svg>创建服务
              </li>
            </div>

          </ul>
        </div>
      </div>
      <div class="left_box">
        <div class="tips">基本信息</div>
        <el-row :gutter="24">
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">服务名称</p>
              <span class="text">{{servingInfo.name}}</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">类型</p>
              <span class="text">{{servingInfo.service_type | serverType}}</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">创建时间</p>
              <span class="text">{{servingInfo.created_at | unix_date}}</span>
            </div>
          </el-col>
        </el-row>
        <el-row :gutter="24">
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">健康检查</p>
              <el-tooltip :content="servingInfo.health_url">
                <span class="text">{{servingInfo.health_url}}</span>
              </el-tooltip>

            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">模型名称</p>
              <span class="text">{{servingInfo.model_repo && servingInfo.model_repo.model_name}}</span>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="grid-content">
              <p class="label">模型版本</p>
              <span class="text">{{servingInfo.model_version && servingInfo.model_version.model_version}}</span>
            </div>
          </el-col>
        </el-row>
        <el-row :gutter="24">
          <el-col :span="24">
            <div class="grid-content">
              <p class="label">资源</p>
              <ul class="select_list" v-if="servingInfo.container_resource_json && servingInfo.container_resource_json.cpu">
                <li class="item config">CPU: {{ servingInfo.container_resource_json && servingInfo.container_resource_json.cpu }} 核</li>
                <li class="item config">GPU: {{ servingInfo.container_resource_json && servingInfo.container_resource_json.gpu }} 张</li>
                <li class="item config">MEMORY: {{ servingInfo.container_resource_json && servingInfo.container_resource_json.memory }} G</li>
              </ul>
            </div>
          </el-col>
        </el-row>
        <el-row :gutter="24">
          <el-col :span="24">
            <div class="grid-content">
              <p class="label">简介</p>
              <span class="text">{{servingInfo.description}}</span>
            </div>
          </el-col>
        </el-row>
        <!-- <ul class="title_box">
          <li class="title">
            <div class="prject_name" @click="goBack">{{ servingInfo.name }}</div>
          </li>
          <li class="date">{{servingInfo.username}} · 创建于 {{ servingInfo.created_at | unix_date }}</li>
        </ul> -->
        <!-- <ul class="select_list">
          <li class="item model">{{ servingInfo.model_path }}</li>
          <li class="item config">CPU: {{ servingInfo.cpu }} / 核</li>
          <li class="item config">GPU: {{ servingInfo.gpu }} / 张</li>
          <li class="item config">CMEMORY: {{ servingInfo.memory }} / GB</li>
        </ul>
        <ul class="select_list">
          <li class="point" v-if="servingInfo.status === 'creating'"></li>
          <li class="point running" v-if="servingInfo.status === 'running'"></li>
          <li class="point stop" v-if="servingInfo.status === 'stop'"></li>
          <li class="point insufficient" v-if="servingInfo.status === 'insufficient'"></li>
          <li class="point fail" v-if="servingInfo.status === 'fail'"></li>
          <li class="item status">{{ servingInfo.status | serving_status}}</li>
          <li class="item interface" v-if="servingInfo.status === 'running'">服务接口：<a :href="servingInfo.serving_url" target="_blank">{{ servingInfo.serving_url }}</a></li>
        </ul> -->
      </div>
    </div>

    <!-- tab标签切换 -->
    <div class="manage_box">
      <el-tabs class="serving-detail-tabs" v-model="activeName" @tab-click="setPageMenu">
        <el-tab-pane label="监控详情" name="watching">
        </el-tab-pane>
        <el-tab-pane label="调用文档" name="doc">
        </el-tab-pane>
        <el-tab-pane label="服务日志" name="log">
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 监控详情模块 -->
    <div class="watching-detail-container" v-show="activeName === 'watching'">
      <!-- 概览 -->
      <ul class="card_list_box">
        <li class="card_list">
          <dx-line-chart-card :cardTitle="'CPU使用率'" :data="servingCpu" :scale="servingCpuScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list">
          <dx-line-chart-card :cardTitle="'GPU使用率'" :data="servingGpu" :scale="servingGpuUsedScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list">
          <dx-line-chart-card :cardTitle="'内存使用率'" :data="servingMemory" :scale="servingMemoryScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list">
          <dx-line-chart-card :cardTitle="'GPU显存'" :data="servingGpuMemory" :scale="servingGpuMemoryScale">
          </dx-line-chart-card>
        </li>
        <li class="card_list">
          <dx-multi-line-chart-card :cardTitle="'网络(Mbps)'" :data="servingNetwork" :scale="servingNetworkScale">
          </dx-multi-line-chart-card>
        </li>
      </ul>
    </div>

    <!-- 服务日志 -->
    <div class="train-log-container" v-show="activeName === 'log'">
      <div class="container_box">
        <div class="log">
          <div class="log_header">
            <span class="title">工作节点(worker)</span>
            <div class="selection">
              <el-select v-model="selectedContainer" placeholder="请选择">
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
    <!-- 文档 -->
    <div class="train-log-container" v-show="activeName === 'doc'">
      <div class="container_box">
        <div class="subTitle">
          <p class="host">访问地址</p>
          <span class="host_url">{{servingInfo.host_url}}</span>
        </div>
        <div class="subTitle">
          <p>API文档</p>
          <!-- <el-tree :data="treeData">
            <div class="custom-tree-node"  slot-scope="{ node,data }">
              <span class="treeLabel">{{ node.label }}</span>
              <el-tooltip :content="data.value">
                <span>{{data.value}}</span>
                <codemirror :value="data.value" :options="options" />
              </el-tooltip>

            </div>
          </el-tree> -->
          <el-collapse v-model="doc">
            <el-collapse-item v-for="(item) in treeData" :name="item.label" :key="item.label" :disabled="!item.children">
              <template slot="title">
                <span class="collapseLabel">{{item.label}}</span>
                <span class="collapseValue">{{item.value}}</span>
              </template>
              <div v-for="(item1) in item.children" :key="item1.label">
                <span v-if="item1.value">{{item1.label}}</span>
                <codemirror v-if="showCode(item.label) && item1.value && item1.label !== '请求方式'" :value="item1.value" :options="options" />
                <pre v-if="item1.label === '请求方式'">{{item1.value}}</pre>
              </div>
            </el-collapse-item>
          </el-collapse>
        </div>
        <div class="subTitle">
          <p>推理示例</p>
          <codemirror :value="code" :options="options" />
        </div>
      </div>
    </div>
    <!-- workbench dialogs -->
    <create-workbench ref="workbenchDialog" :editType="editType" @close="closeWorkbenchConfig" @create="createWorkbenchConfig">
    </create-workbench>
  </div>
</template>

<script src="./index.js"></script>


<style lang="scss">
@import './index.scss';
</style>
