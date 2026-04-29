<!--
 * @Description: Json参数导入
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-08 18:03:44
 * @LastEditors: lym
 * @LastEditTime: 2024-08-23 15:19:10
-->
<template>
  <el-dialog class="import-params" :close-on-click-modal="false" :title="$t('common.importArgs')" width="550px" :visible="true" @close="closeDialog">
    <el-dialog
      width="30%"
      :title="$t('common.example')"
      :visible.sync="innerVisible"
      append-to-body
    >
      <img :src="imageExample" class="img-container">
      <span slot="footer" class="dialog-footer">
        <el-button size="mini" @click="copyJson()">{{ $t('common.copy') }}</el-button>
      </span>
    </el-dialog>
    <div class="editor-container">
      <div class="form-title"> {{ $t('common.jsonInput') }} <span class="toCheckExample" @click="checkExample(true)">{{ $t('common.example') }}</span></div>
      <json-editor ref="jsonEditor" key="jsonEditor" v-model="value" />
      <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
    </div>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">{{ $t('common.cancel1') }}</el-button>
      <el-button size="mini" type="primary" :loading="submitLaoding" @click="submitForm">
        {{ $t('common.confirm1') }}
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import JsonEditor from './json-editor.vue'
const jsonData = {
  // 色调
  'hue': 0,
  // 对比度
  'contrast': 0,
  // 亮度
  'brightness': 0,
  // 饱和度
  'saturation': 0,
  // 自然饱和度
  'vibrance': 0,
  // 锐化
  'sharpen': 0
}

export default {
  name: 'ImportParams',
  components: {
    JsonEditor
  },
  props: {
    editType: { type: String, default: 'create' }
  },
  data() {
    return {
      submitLaoding: false,
      innerVisible: false,
      value: '',
      errorMessage: '',
      jsonData, // 示例复制
      imageExample: require('@/assets/images/example.png'), // eslint-disable-line
    }
  },
  methods: {
    // 关闭
    closeDialog() {
      this.$emit('closeDialog', false)
    },
    // 查看示例
    checkExample(flag) {
      this.innerVisible = flag
    },
    // 复制json输入至粘贴板
    copyJson() {
      // 浏览器是否支持
      if (!document.execCommand) {
        this.$message({
          message: this.$t('common.browserTip'),
          type: 'warning'
        })
        return
      }
      const temptextArea = document.createElement('textarea')
      temptextArea.value = JSON.stringify(this.jsonData)
      document.body.appendChild(temptextArea)
      // temptextArea.focus()会引起滑动问题
      temptextArea.select()
      temptextArea.setSelectionRange ? temptextArea.setSelectionRange(0, temptextArea.value.length) : temptextArea.select()
      const result = document.execCommand('copy')
      document.body.removeChild(temptextArea)
      // 关闭弹框
      this.$message({
        message: this.$t('common.copySuccess'),
        type: 'success',
        offset: 150
      })
      this.checkExample(false)
      return result
    },
    // 提交
    submitForm() {
      const error = this.$refs.jsonEditor.jsonEditor.state.lint.marked
      if (error.length) {
        this.errorMessage = error[0].__annotation.message
        return
      } else {
        this.errorMessage = ''
      }
      const params = JSON.parse(this.$refs.jsonEditor.jsonEditor.getValue())
      if (!(Object.prototype.toString.call(params) === '[object Object]')) {
        this.errorMessage = this.$t('common.jsonTip')
        return
      }
      let isRight = true // 参数是否为数字
      for (const item in params) {
        params[item] = Number(params[item])
        isRight = isNaN(params[item])
        if (isRight) {
          this.errorMessage = this.$t('common.argsTip', { item })
          return
        }
      }
      this.$emit('submitParams', params)
    }
  }
}
</script>

<style lang="scss" scoped>
.import-params {
  /deep/ .el-dialog .el-dialog__body {
    padding: 20px 20px 10px 20px !important;
  }
  /deep/ .el-textarea {
    width: 100% !important;
  }
  /deep/ .el-form-item__content {
    margin-left: 0 !important;
  }
  .form-title {
    color: #717276;
    margin-bottom: 13px;
  }
  .toCheckExample{
    margin-left: 5px;
    color: #4496ff;
    cursor: pointer;
  }
  .error-message {
    font-size: 14px;
    margin: 10px 0;
    color: #F5222D;
  }
  // codemirror 自定义修改
  /deep/.cm-s-3024-day.CodeMirror { border: 1px solid #eee;}
  /deep/.cm-s-3024-day .CodeMirror-gutters {background-color: #fff;}

}
.img-container {
  width: 100%;
}
/deep/ .CodeMirror-lint-tooltip {
  z-index: 2022 !important;
}
</style>

