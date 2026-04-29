<template>
  <el-dialog
    class="down_dialog box"
    :close-on-click-modal="false"
    :title="trainName"
    @close="close"
    :visible="showType">
    <div class="container_box">
      <el-row :gutter="30">
        <el-col :span="7.5" style="margin-left: 20px;">
          <dx-line-chart-card
            :cardTitle="'CPU使用率'"
            :data="cpuData"
            :scale="cpuScale">
          </dx-line-chart-card>
        </el-col>

        <el-col :span="7.5">
          <dx-line-chart-card
            :cardTitle="'GPU使用率'"
            :data="gpuUsedData"
            :scale="gpuUsedScale">
          </dx-line-chart-card>
        </el-col>

        <el-col :span="7.5">
          <dx-line-chart-card
            :cardTitle="'内存使用率'"
            :data="memoryData"
            :scale="memoryScale">
          </dx-line-chart-card>
        </el-col>
      </el-row>
    </div>
  </el-dialog>
</template>

<script>
export default {
  name: 'CheckMonitor',

  data() {
    return {
      showType: false,
    };
  },

  props: {
    trainName: { type: String, default: '' },
    cpuData: { type: Array, default: () => {} },
    cpuScale: { type: Array, default: () => {} },
    gpuUsedData: { type: Array, default: () => {} },
    gpuUsedScale: { type: Array, default: () => {} },
    memoryData: { type: Array, default: () => {} },
    memoryScale: { type: Array, default: () => {} },
  },

  methods: {
    show() {
      this.showType = true;
    },
    close() {
      this.command = this.commandData;
      this.showType = false;
      this.$emit('stopTimer');
    },
  },
};
</script>

<style lang="scss">
.container_box{
  width: 100%;
  padding: 8px 8px 12px;
  background-color: #FAFAFA;
  box-sizing: border-box;
  overflow: hidden;
}

.box {
  .el-dialog {
    background-color: #FAFAFA;
    .el-header {
      background-color: #fff;
    }
    .el-dialog__header {
      width: 1440px;
      margin: 0 auto;
    }
    .el-dialog__body {
      width: 1440px;
      padding: 20px;
      margin: 0 auto;
    }
    .container_box {
      background-color: #FAFAFA;
    }
  }
}
</style>
