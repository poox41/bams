<template>
  <div class="gpu-container">
    <!-- GPU监控 -->
    <ul class="select_container">
      <li class="select_group">
        <div class="select_name">节点</div>
        <el-select size="small" v-model="selectedNode" placeholder="请选择节点" @change="value => changeSelection(value,true)" v-if="selectedNode">
          <el-option
            v-for="(item) in nodeList"
            :key="item.instance"
            :label="item.instance.split(':')[0]"
            :value="item.instance">
          </el-option>
        </el-select>
      </li>
      <li class="select_group">
        <div class="select_name">GPU卡</div>
        <el-select size="small" v-model="selectedGpu" placeholder="请选择GPU卡" @change="changeSelectionGpu">
          <el-option
            v-for="(item, index) in gpuList"
            :key="index"
            :label="item"
            :value="item">
          </el-option>
        </el-select>
      </li>
      <li class="select_group">
        <div class="select_name">查询范围</div>
        <el-select size="small" v-model="range" placeholder="请选择查询范围" @change="changeSelection">
          <el-option
            v-for="(item, index) in durations"
            :key="index"
            :label="item.name"
            :value="item.value">
          </el-option>
        </el-select>
      </li>
      <li class="select_group">
        <div class="select_name">数据周期</div>
        <el-select size="small" v-model="step" placeholder="请选择刷新时间" @change="changeSelection">
          <el-option
            v-for="(item, index) in refreshtimes"
            :key="index"
            :label="item.name"
            :value="item.value">
          </el-option>
        </el-select>
      </li>
    </ul>
    <!-- 监控卡片盒子 -->
    <ul class="card_list_box" id="canvasBox">
      <li class="card_list">
        <div class="title_chart_box">
          <div class="box_title">GPU使用率</div>
          <div class="box_content">
            <dx-line-chart
              :xData="gpuUsedXData"
              :userStyle="userStyle"
              :config="gpuUsedConfig">
            </dx-line-chart>
          </div>
        </div>
      </li>
      <li class="card_list">
        <div class="title_chart_box">
          <div class="box_title">GPU显存使用率</div>
          <div class="box_content">
            <dx-line-chart
              :xData="memoryXData"
              :userStyle="userStyle"
              :config="memoryConfig">
            </dx-line-chart>
          </div>
        </div>
      </li>
      <li class="card_list">
        <div class="title_chart_box">
          <div class="box_title">温度</div>
          <div class="box_content">
            <dx-line-chart
              :xData="gpuTemperatureXData"
              :userStyle="userStyle"
              :config="gpuTemperatureConfig">
            </dx-line-chart>
          </div>
        </div>
      </li>
      <li class="card_list">
        <div class="title_chart_box">
          <div class="box_title">功耗</div>
          <div class="box_content">
            <dx-line-chart
              :xData="gpuEnergyXData"
              :userStyle="userStyle"
              :config="gpuEnergyConfig">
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
