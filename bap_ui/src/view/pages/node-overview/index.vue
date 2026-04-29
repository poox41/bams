<template>
  <div class="node-container">
    <!-- 自定义监控盒子 -->
    <ul class="card_user_box">
      <!-- 节点总数 -->
      <li class="card_list">
        <div class="title_number_box">
          <div class="box_title">节点选择</div>
          <div class="box_content">
            <div class="text">
              <div class="dropdown">
                <el-dropdown class="node-dropdown">
                  <span class="el-dropdown-link">
                    {{ selectedNode.split(':')[0] }}<i class="el-icon-arrow-down el-icon--right"></i>
                  </span>
                  <el-dropdown-menu slot="dropdown">
                    <el-dropdown-item v-for="(item, index) in nodeList" :key="index" v-text="item.name.split(':')[0]" @click.native="changeSelection(item.name)">
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </el-dropdown>
              </div>
            </div>
          </div>
        </div>
      </li>
      <!-- 正在运行任务数 / 任务总数 -->
      <!-- <li class="card_list">
        <div class="title_number_box">
          <div class="box_title">正在运行任务数 / 任务总数</div>
          <div class="box_content">
            <div class="text">
              <div class="number">{{ runningJobCount }}</div>
              <div class="symbol"> / {{ totalJobCount }}</div>
            </div>
          </div>
        </div>
      </li> -->
      <!-- GPU使用率 -->
      <li class="card_list">
        <div class="title_number_box">
          <div class="box_title">GPU使用率</div>
          <div class="box_content">
            <div class="text">
              <div class="number">{{ gpuUsageNumbe }}</div>
              <div class="symbol">%</div>
            </div>
          </div>
        </div>
      </li>
      <!-- GPU使用数 / GPU总数 -->
      <!-- <li class="card_list">
        <div class="title_number_box">
          <div class="box_title">GPU已使用数 / GPU总数</div>
          <div class="box_content">
            <div class="text">
              <div class="number">{{ runningNodeCount }}</div>
              <div class="symbol"> / {{ totalNodeCount }}</div>
            </div>
          </div>
        </div>
      </li> -->
    </ul>
    <!-- 监控卡片盒子 -->
    <ul class="card_list_box" id="canvasBox">
      <li class="card_list">
        <div class="title_chart_box">
          <div class="box_title">CPU</div>
          <div class="box_content">
            <dx-line-chart :xData="cpuUsedXData" :userStyle="userStyle" :config="cpuUsedConfig">
            </dx-line-chart>
          </div>
        </div>
      </li>
      <li class="card_list">
        <div class="title_chart_box">
          <div class="box_title">内存</div>
          <div class="box_content">
            <dx-line-chart :title="'内存'" :xData="memoryXData" :userStyle="userStyle" :config="memoryConfig">
            </dx-line-chart>
          </div>
        </div>
      </li>
      <li class="card_list">
        <div class="title_chart_box">
          <div class="box_title">网络</div>
          <div class="box_content">
            <dx-line-chart :title="'内存'" :xData="networkXData" :userStyle="userStyle" :config="networkConfig">
            </dx-line-chart>
          </div>
        </div>
      </li>
      <li class="card_list">
        <div class="title_chart_box">
          <div class="box_title">硬盘</div>
          <div class="box_content">
            <dx-line-chart :title="'内存'" :xData="diskXData" :userStyle="userStyle" :config="diskConfig">
            </dx-line-chart>
          </div>
        </div>
      </li>
    </ul>
  </div>
</template>

<script src="./index.js">
</script>

<style lang="scss">
@import './index.scss';
</style>
