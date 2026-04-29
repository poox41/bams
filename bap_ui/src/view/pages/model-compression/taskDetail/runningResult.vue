<!--
 * @Description: 创建压缩版本
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-25 13:58:49
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-08 15:18:28
-->
<template>
  <el-dialog
    title="获取执行结果"
    :close-on-click-modal="false"
    width="650px"
    @close="close"
    :visible="true">
    <!-- content -->
    <el-form
      :model="form"
      :rules="rules"
      label-width="110px"
      ref="form"
      @submit.native.prevent>
      <el-form-item
        label="版本号"
        prop="compress_version">
        <el-input
          v-model="form.compress_version"
          size="small"
          placeholder="请输入版本号">
        </el-input>
      </el-form-item>
      <el-form-item label="执行结果文件" prop="result_path"  key="result_path">
        <el-input
          v-model="form.result_path"
          size="small"
          placeholder="请输入执行结果文件">
        </el-input>
      </el-form-item>
    </el-form>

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
        :loading="subLoading"
        @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
// eslint-disable-next-line
import ModelCompression from '@/services/model-compression.service';

export default {
  name: 'RunningResult',
  props: {
    modelCompressId: { type: String, default: '' },
  },

  data() {
    return {
      form: {
        compress_version: '',
        result_path: ''
      },
      rules: {
        compress_version: [
          { required: true, message: '请输入归档版本号', trigger: 'blur' },
          // { pattern: /^[0-9.]{1,64}$/, message: '名称只能由数字组成,64字符以内' },
        ],
        result_path: [
          { required: true, message: '请输入执行结果文件', trigger: 'blur' },
        ]
      },
      subLoading: false
    };
  },

  computed: {
    ...get('space/*')
  },

  methods: {
    close() {
      this.$emit('close', false);
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          this.subLoading = true;
          ModelCompression.getResult(this.space.id, this.modelCompressId, this.form).then(() => {
            this.$message({
              showClose: true,
              message: '执行结果获取成功！',
              type: 'success'
            });
            this.close();
          }).finally(() => {
            this.subLoading = false;
          });
        }
      });
    },
    resetForm() {
      this.$refs.form.resetFields();
    },
  },
};
</script>

<style lang="scss" scoped>
.rightSelect {
  margin-left: 0;
  .el-form-item {
    width: 117px !important;
    margin-left: 10px;
    float: left;
    &:first-child{
      margin-left: 0;
    }
    .el-input{
      width: 117px !important;
    }
    .el-form-item__content{
      margin-left: 0 !important;
    }
  }
  .el-input-group__append{
    padding: 0 10px;
  }
}
/deep/.training-task .el-form-item__content{
  display: flex;
}
/deep/.long_select .el-input {
  width: 150px !important;
}
</style>
