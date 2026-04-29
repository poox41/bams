<template>
  <el-dialog
    title="运行命令"
    :close-on-click-modal="false"
    width="600px"
    @close="close"
    @edit="submitForm"
    :visible="showType">
    <div class="container_box">
      <div class="left_name">运行参数</div>
      <div class="right_input">
        <el-input type="textarea" v-model="command" placeholder="运行命令："></el-input>
      </div>
    </div>
    <!-- footer -->
    <span
      slot="footer"
      class="dialog-footer">
      <el-button
        size="mini"
        @click="close">
        取 消
      </el-button>
      <el-button
        size="mini"
        type="primary"
        @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
export default {
  name: 'CommandLine',

  props: {
    commandData: { type: String, default: '' },
  },

  data() {
    return {
      showType: false,
      command: this.commandData,
    };
  },

  watch: {
    commandData: {
      immediate: true,
      handler(newData) {
        this.command = newData;
      },
    },
  },

  methods: {
    show() {
      this.showType = true;
    },
    close() {
      this.command = this.commandData;
      this.showType = false;
    },
    submitForm() {
      this.$emit('edit', this.command);
      this.showType = false;
    },
  },
};
</script>

<style lang="scss">
.container_box{
  width: 100%;
  padding: 8px 8px 12px;
  background-color: #fff;
  box-sizing: border-box;
  overflow: hidden;
  .left_name{
    width: 80px;
    height: 20px;
    line-height: 20px;
    font-size: 16px;
    color: rgba($color: #000000, $alpha: 0.4);
    float: left;
  }
  .right_input{
    width: 420px;
    height: auto;
    overflow: hidden;
    float: left;
    textarea{
      min-height: 100px !important;
      background-color: #fafafa;
    }
    .el-textarea {
      width: 420px !important;
    }
  }
}
</style>
