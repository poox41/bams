<!--
 * @Description: tip形式的dialog
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-10-18 14:25:49
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-10-27 10:03:21
-->
<template>
  <div class="tip-dialog">
    <div v-if="visible" class="tip-dialog-container">
      <div class="tip-dialog-top">
        <div><i class="iconfont container-icon" :class="iconfont"></i><span class="continter-title">{{ label }}</span></div>
        <div @click="cancel"> <i class="iconfont iconguanbidefuben container-close"></i></div>
      </div>
      <div class="tip-dialog-content">
        {{ content }}
      </div>
      <div class="tip-dialog-footer">
        <el-button @click="cancel">取消</el-button>
        <el-button type="primary" @click="sumbit">确认</el-button>
      </div>
    </div>
    <slot></slot>
  </div>
</template>

<script>
export default {
  props: {
    label: {
      type: String,
      default: '修改配置'
    },
    iconfont: {
      type: String,
      default: 'iconcuowushuai'
    },
    content: {
      type: String,
      default: ''
    },
    visible: {
      type: Boolean,
      default: false
    }
  },
  methods: {
    cancel() {
      this.$emit('update:visible', false)
    },
    sumbit() {
      this.$emit('update:visible', false)
      this.$emit('toSubmit')
    }
  }
}
</script>

<style  lang="scss" scoped>
.tip-dialog {
  position: relative;
  font-size: 14px;
  .tip-dialog-top{
    display: flex;
    justify-content:space-between;
  }
  .continter-title {
    color: #3D444F;
    margin-left: 10px;
  }
  .container-icon {
    color: #FAC057;
  }
  .container-close {
    color: #9AA3AF;
    cursor: pointer;
  }
}
.tip-dialog-container {
  min-width: 330px;
  min-height: 158px;
  background-color:#fff;
  border: 1px solid #eee;
  border-radius: 3px;
  padding: 15px 16px;
  position: absolute;
  bottom: 43px;
  right: -140px;
  z-index: 99;
}
.tip-dialog-content {
  color: #595F69;
  padding: 8px 9px 8px 27px;
  word-wrap: break-word;
  line-height: 26px;
  text-align: left;
}
.tip-dialog-footer {
  margin-top: 6px;
}
.tip-dialog-container:after {
  content: "";
  border: 8px transparent solid;
  border-top-color:#fff;
  position: absolute;
  bottom: -16px;
  right: 162px;
  z-index: 199;
}
</style>
