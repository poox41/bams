<template>
  <div class="node-container">
    <!-- 集群监控 -->
    <div class="cluster-monitor">
      <div class="top">
        <div class="title">{{title}}</div>
        <el-dropdown class="node-dropdown">
          <span class="el-dropdown-link">
            {{ selectedNode.split(':')[0] }}<i class="el-icon-arrow-down el-icon--right"></i>
          </span>
          <el-dropdown-menu slot="dropdown">
            <el-dropdown-item
              v-for="(item, index) in nodeList"
              :key="index"
              v-text="item.name.split(':')[0]"
              @click.native="changeSelection(item.name)">
            </el-dropdown-item>
          </el-dropdown-menu>
        </el-dropdown>
      </div>
    </div>

    <!-- 自定义监控盒子 -->
    <ul class="card_user_box">
      <li class="card_list">
        <!-- GPU活跃率 -->
        <dx-color-gauge-card
          :cardTitle="'GPU活跃率'"
          :data="gpuUsageData">
        </dx-color-gauge-card>
      </li>
      <li class="card_list">
        <!-- 任务数量统计的card -->
        <div class="job-container">
          <div class="header-container">
            <div class="title">正在运行任务数 / 任务总数</div>
          </div>
          <div class="count-container">
            <span class="runningCount">{{ runningJobCount }}</span>
            <span class="totalCount"> / {{ totalJobCount }}</span>
          </div>
        </div>
      </li>
      <li class="card_list">
        <!-- GPU节点统计的card -->
        <div class="node-container" v-if="!isNode">
          <div class="header-container">
            <div class="title">GPU节点统计</div>
          </div>
          <div class="count-container">
            <div class="left">
              <p class="text">节点数</p>
              <p class="nodeCount">{{ nodeCount }}</p>
            </div>
            <div class="right">
              <p class="text">使用数 / 总数</p>
              <p class="nodeCount hasBorder">
                <span class="runningCount">{{ runningNodeCount }}</span>
                <span class="totalCount"> / {{ totalNodeCount }}</span>
              </p>
            </div>
          </div>
        </div>
        <div class="job-container" v-if="isNode">
          <div class="header-container">
            <div class="title">GPU使用数 / GPU总数</div>
          </div>
          <div class="count-container">
            <span class="runningCount">{{ runningNodeCount }}</span>
            <span class="totalCount"> / {{ totalNodeCount }}</span>
          </div>
        </div>
      </li>
    </ul>
    <!-- 监控卡片盒子 -->
    <ul class="card_list_box">
      <li class="card_list">
        <dx-line-chart-card
          :cardTitle="'CPU使用率'"
          :data="cpuData"
          :scale="cpuScale">
        </dx-line-chart-card>
      </li>
      <li class="card_list">
        <dx-multi-line-chart-card
          :cardTitle="'内存(GiB)'"
          :data="memoryData"
          :scale="memoryScale">
        </dx-multi-line-chart-card>
      </li>
      <li class="card_list">
        <dx-multi-line-chart-card
          :cardTitle="'网络(Mbps)'"
          :data="networkData"
          :scale="networkScale">
        </dx-multi-line-chart-card>
      </li>
      <li class="card_list">
        <dx-multi-line-chart-card
          :cardTitle="'硬盘(Mbps)'"
          :data="diskData"
          :scale="diskScale">
        </dx-multi-line-chart-card>
      </li>
      <li class="card_list" v-if="totalNodeCount && selectedNode === '集群概览'">
        <dx-line-chart-card
          :cardTitle="'GPU使用率'"
          :data="gpuUsedData"
          :scale="gpuUsedScale">
        </dx-line-chart-card>
      </li>
      <li class="card_list" v-if="totalNodeCount && selectedNode === '集群概览'">
        <dx-line-chart-card
          :cardTitle="'GPU显存'"
          :data="gpuMemoryUsedData"
          :scale="gpuMemoryUsedScale">
        </dx-line-chart-card>
      </li>
      <!-- GPU list -->
      <li class="card_list"
        v-show="totalNodeCount && gpuUsedTwoData.length > 0"
        v-for="(row, index) in gpuUsedTwoData"
        :key="index">
        <dx-multi-line-chart-card
          :cardTitle="'GPU['+index+']'"
          :data="row"
          :scale="gpuUsedTwoScale">
        </dx-multi-line-chart-card>
      </li>
    </ul>

  </div>
</template>

<script src="./index.js">
</script>

<style lang="scss">
@import './index.scss';
</style>
