<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-04-29 13:59:55
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-29 14:59:43
-->
<template>
  <el-dialog
    class="dialog_log_check" :close-on-click-modal="false" height="500px" title="推理日志" width="700px" @close="closeDialog" :visible="true"
  >
    <div class="train-log-container">
      <div class="container_box">
        <div class="log">
          <pre class="log" ref="log">
            <div class="log_content" ref="logWrapper">
              {{ logContent }}
            </div>
          </pre>
        </div>
      </div>
    </div>
  </el-dialog>
</template>
<script>
import { get } from 'vuex-pathify';
import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line
export default {
  props: ['repoId', 'versionId', 'predictId', 'predictStatus'],
  data() {
    return {
      logContent: '',
      logTimer: null
    };
  },
  watch: {
    predictStatus: (newVal) => {
      if (newVal === 'RUNNING') {
        this.getLog();
        this.refreshLog();
      } else {
        this.getLog();
      }
    }
  },
  computed: {
    ...get('space/*'),
  },
  created() {
    if (this.predictStatus === 'RUNNING') {
      this.getLog();
      this.refreshLog();
    } else {
      this.getLog();
    }
  },
  methods: {
    closeDialog() {
      clearInterval(this.logTimer);
      this.logTimer = null;
      this.$emit('closeDialog', false);
    },
    // 日志查看
    getLog() {
      ModelRepository.getPredictLog(this.space.id, this.repoId, this.versionId, this.predictId).then((res) => {
        this.logContent = res.data.log;
        this.logScrollBottom();
      });
    },
    // 定时刷新日志
    refreshLog() {
      this.logTimer = setInterval(() => {
        this.getLog();
      }, 5000);
    },
    // 日志滚动到最底部
    logScrollBottom() {
      const logEl = this.$refs.log;
      logEl.scrollTop = logEl.scrollHeight;
    },
  }
};
</script>
<style lang="scss" scoped>
.dialog_log_check {
  /deep/.el-dialog__body {
    padding: 10px !important;
  }
  /deep/.el-dialog__body {
    min-height: 435px;
  }
}
.train-log-container {
  // padding: 20px 0;
}
.container_box{
  width: 100%;
  padding: 15px 8px 12px;
  background-color: #fff;
  box-shadow: 0px 2px 4px rgba($color: #DDDDDD, $alpha: 0.5);
  box-sizing: border-box;
  overflow: hidden;
  &.nobg{
    background-color: transparent;
    box-shadow: none;
  }
  .mt10{
    margin-top: 10px;
  }
  .result {
    display: flex;
    height: 100%;
    flex-direction: row;
    .result_content{
      flex: 1;
      min-height: 300px;
      // padding: 0 30px;
      box-sizing: border-box;
      .result_header {
        margin-bottom: 30px;
        display: flex;
        .count {
          height: 24px;
          line-height: 24px;
        }
        .download_all{
          margin-left: 10px;
          display: flex;
          overflow: hidden;
          .button{
            margin-left: 10px;
            display: block;
            padding: 0 10px;
            height: 24px;
            line-height: 24px;
            background-color: #409eff;
            color: #fff;
            font-size: 10px;
            border-radius: 4px;
            text-align: center;
            text-decoration: none;
            float: left;
            &:hover{
              background-color: #3483d3;
            }
          }
        }
      }
      .result_content_list {
        flex: 1;
        height: 340px;
        overflow: hidden;
        overflow-y: scroll;
        &::-webkit-scrollbar {
          display:none
        }
      }
    }
  }
  .no-result {
    height: 320px;
    .waitingText {
      display: block;
      font-size: 14px;
      color: rgba($color: #000000, $alpha: 0.4);
      height: 320px;
      line-height: 320px;
      text-align: center;
    }
  }
  .log {
    display: flex;
    flex-direction: column;
    height: 100%;
    .log_header {
      display: flex;
      padding-bottom: 10px;
      .title {
        padding-left: 25px;
        font-size: 14px;
        height: 40px;
        line-height: 40px;
        overflow: hidden;
      }
      .selection {
        margin-left: 30px;
      }
    }
    .log {
      height: 400px;
      overflow: auto;
      overflow-y: scroll;
      position: relative;
      word-wrap: break-word;
      background-color: #272727;
      .log_content {
        color: #fff;
        background-color: #272727;
        padding: 0 30px;
        white-space: pre-line;
      }
    }
  }
}
</style>
