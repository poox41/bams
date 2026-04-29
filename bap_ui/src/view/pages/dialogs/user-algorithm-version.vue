<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-17 16:23:42
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-25 10:09:11
-->
<template>
  <el-dialog class="creat_version_box" :close-on-click-modal="false" title="自定义算法版本" width="600px" @close="close" @edit="submitForm" :visible="showType">
    <el-form :model="form" :rules="rules" label-width="100px" ref="form">
      <el-form-item label="版本名称" prop="version_tag">
        <el-input v-model="form.version_tag" placeholder="请输入版本名称" size="small"></el-input>
      </el-form-item>
      <el-form-item label="简介" prop="description">
        <el-input v-model="form.description" maxlength="512" auto-complete="off" size="small" placeholder="请输入简介">
        </el-input>
      </el-form-item>
    </el-form>

    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="close">取 消</el-button>
      <el-button size="mini" type="primary" @click="submitForm">确 定</el-button>
    </span>
  </el-dialog>
</template>

<script>
import { cloneDeep } from 'lodash';

export default {
  name: "UserVersion",

  // props: {
  //   defaultVersionName: { type: String, default: "" }
  // },

  data() {
    return {
      showType: false,
      form: {
        version_tag: '',
        description: ''
      },
      rules: {
        version_tag: [
          { required: true, message: "请输入版本名称", trigger: "blur" },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ]
      }
    };
  },

  // watch: {
  //   defaultVersionName: {
  //     immediate: true,
  //     handler(newData) {
  //       this.form.version_tag = newData;
  //     }
  //   }
  // },

  methods: {
    show() {
      this.showType = true;
    },
    close() {
      this.showType = false;
      this.resetForm();
      this.$emit("close");
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const data = cloneDeep(this.form);
          this.$emit("edit", data);
          this.showType = false;
        }
      });
    },
    resetForm() {
      this.$refs.form.resetFields();
    }
  }
};
</script>

<style lang="scss">
.creat_version_box {
  .el-input {
    width: 280px !important;
  }
}
</style>
