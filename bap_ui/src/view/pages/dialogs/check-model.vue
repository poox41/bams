<template>
  <el-dialog
    :close-on-click-modal="false"
    class="down_dialog model_box1"
    @close="close"
    :visible="showType">
    <div class="container_box1">
      <el-tabs
        v-model="activeName">
        <el-tab-pane
          label="训练结果"
          name="result">
          <div class="result">
            <div class="result_header">
              <span>共{{ fileCount }}个文件</span>
              <a :href="downloadAllUrl" download>
                <el-button
                  class="downloadAllBtn"
                  type="primary"
                  size="mini">
                  下载全部
                </el-button>
              </a>
            </div>
            <div class="result_content">
              <ul>
                <li
                  v-for="(item, index) in fileList"
                  :key="index">
                  <a :href="item.download_url" download>{{ item.name }}</a>
                </li>
              </ul>
            </div>
          </div>
        </el-tab-pane>
        <el-tab-pane
          label="训练日志"
          name="log">
          <div class="log1">
            <div class="log_header">
              <span class="title">工作节点(worker)</span>
              <div class="selection">
                <el-select
                  v-model="selectedContainer"
                  size="mini"
                  placeholder="请选择"
                  @change="changeSelection">
                  <el-option
                    v-for="(item, index) in containerList"
                    :key="index"
                    :label="item.container_name"
                    :value="item.container_name">
                  </el-option>
                </el-select>
              </div>
            </div>
            <div class="log_content">
              {{ logContent }}
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </el-dialog>
</template>

<script>
export default {
  name: 'CheckModel',
  props: {
    fileList: { type: Array, default: () => {} },
    containerList: { type: Array, default: () => {} },
    downloadAllUrl: { type: String, default: '' },
  },

  data() {
    return {
      showType: false,
      activeName: 'result',
      selectedContainer: '',
      logContent: '',
      // downloadAllUrl: '',
    };
  },

  watch: {
    // 后端返回的文件列表里有一个是“下载全部”的包，要把它提出来。
    // 这个后端二期的时候会优化，暂时由前端提取。
    // fileList: {
    //   immediate: true,
    //   handler(newData) {
    //     if (newData.length) {
    //       const target = newData.find(item => (item.name.includes('.zip')));
    //       const downloadAllUrl = target.download_url;
    //       this.downloadAllUrl = downloadAllUrl;
    //     }
    //   }
    // },

    containerList: {
      immediate: true,
      handler(newData) {
        if (newData.length) {
          const data = newData[0];
          this.selectedContainer = data;
          if (this.selectedContainer) {
            this.logContent = newData[0].container_logs;
          } else {
            this.logContent = '';
          }
        }
      },
    },
  },

  computed: {
    fileCount() {
      if (this.fileList.length) {
        return this.fileList.length;
      }
      return 0;
    },
  },

  methods: {
    show() {
      this.showType = true;
    },
    close() {
      this.showType = false;
    },
    changeSelection() {
      // this.logContent = this.selectedContainer.container_logs;
      const target = this.containerList.find(item => item.container_name === this.selectedContainer);
      this.logContent = target.container_logs;
    },
  },
};
</script>

<style lang="scss">
.model_box1 {
  .el-dialog__header {
    height: 0 !important;
    padding: 0 !important;
  }
  .el-dialog__body {
    padding: 0 20px !important;
    height: 100%;
    width: 1440px;
    margin: 0 auto;
  }
}
.container_box1{
  .el-tabs {
    height: 100%;
    .el-tabs__content {
      height: calc(100% - 55px);
      .el-tab-pane {
        height: 100%;
      }
    }
  }
  height: 100%;
  width: 100%;
  padding: 8px 8px 12px;
  background-color: #fff;
  box-sizing: border-box;
  overflow: hidden;
  .result {
    display: flex;
    flex-direction: column;
    height: 100%;
    .result_header {
      margin-bottom: 10px;
      .downloadAllBtn {
        margin-left: 30px;
      }
    }
    .result_content {
      flex: 1;
      background-color: #FAFAFA;
      padding: 10px;
      height: 265px;
      // box-shadow: 0px 2px 4px rgba($color: #DDDDDD, $alpha: 0.5);
      overflow: hidden;
      overflow-y: scroll;
      &::-webkit-scrollbar {
        display:none
      }
    }
  }
  .log1 {
    display: flex;
    flex-direction: column;
    height: 100%;
    .log_header {
      margin-bottom: 10px;
      display: flex;
      .title {
        font-size: 16px;
      }
      .selection {
        margin-left: 30px;
      }
    }
    .log_content {
      flex: 1;
      background-color: #FAFAFA;
      padding: 10px;
      height: 265px;
      overflow: hidden;
      overflow-y: scroll;
      white-space: pre-line;
    }
  }
}
</style>
