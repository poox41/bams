<!--
 * @Description: 修改版本信息
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-01 16:43:08
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-15 10:19:19
-->
<template>
  <el-dialog class="create-resource" :close-on-click-modal="false" :title="typeName + '版本信息'" width="550px" @close="closeDialog" :visible="true">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="版本号" prop="model_version">
        <el-input v-model="form.model_version" auto-complete="off" size="small" placeholder="请输入版本号"></el-input>
      </el-form-item>
      <el-form-item label="版本描述" prop="desc"  key="desc">
        <el-input v-model="form.desc" maxlength="512" type="textarea" resize="none" auto-complete="off" size="small" placeholder="请输入版本描述"></el-input>
      </el-form-item>
    </el-form>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button size="mini" type="primary" @click="submitForm" :loading="submitLaoding">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import { cloneDeep } from 'lodash';
import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line

export default {
  name: 'EditVersionInfo',
  props: {
    versionInfo: { type: Object, default: () => {} },
    repoId: { type: String, default: '' }
  },
  data() {
    return {
      typeName: '',
      submitLaoding: false,
      form: {
        model_version: '',
        desc: ''
      },
      rules: {
        model_version: [
          { required: true, message: '请输入版本号', trigger: 'blur' },
        ],
      }
    };
  },
  created() {
    this.form = cloneDeep(this.versionInfo);
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    // 关闭
    closeDialog() {
      this.$emit('closeDialog', false);
    },
    // 提交
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        console.log(this.form);
        this.operateModel();
      });
    },
    operateModel() {
      this.submitLaoding = true;
      ModelRepository.editVersion(this.space.id, this.repoId, this.form.id, this.form).then(() => {
          this.$message({
            showClose: true,
            message: '版本信息修改成功！',
            type: 'success'
          });
          // 关闭弹框
          this.$emit('closeDialog', true);
        }).finally(() => {
          this.submitLaoding = false;
        });
    }
  }
};
</script>

<style lang="scss" scoped>
.create-resource {
  /deep/ .el-select .el-input, /deep/ .el-input-number, /deep/ .el-input, /deep/  .el-textarea {
    width: 280px !important;
  }
  /deep/ .el-input-number .el-input__inner {
    text-align: left !important;
  }
}
</style>

