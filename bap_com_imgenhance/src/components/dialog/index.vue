<!--
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2021-04-06 14:30:42
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-06-23 11:37:14
-->
<template>
  <el-dialog
    :title="dialogTitle"
    :visible.sync="dialogVisible"
    :width="width"
    class="dialog"
    :append-to-body="appendToBody"
    center
    @close="OnClose"
  >
    <slot name="form" :formData="formData"></slot>
    <div slot="footer" class="dialog-footer">
      <el-button plain @click="OnClose">取 消</el-button>
      <el-button type="primary" @click="OnSubmit">确 定</el-button>
    </div>
  </el-dialog>
</template>

<script>
import dialog from '@/mixins/dialog-slot'

export default {
  name: 'Dialog',
  mixins: [dialog],
  data() {
    return {
      formData: {
        aaa: ''
      }
    }
  }

}
</script>

<style lang="scss" scoped>
.dialog {
  padding: 20px;
}
>>>.el-dialog__header, >>>.el-dialog__footer  {
  background-color: #F5F7FA;
}
>>>.el-dialog__header {
  border-bottom: 1px solid #CCD1D9;
  padding: 8px 16px;
}
>>>.el-dialog__footer {
  border-top: 1px solid #CCD1D9;
  padding: 9px 16px;
}
</style>
