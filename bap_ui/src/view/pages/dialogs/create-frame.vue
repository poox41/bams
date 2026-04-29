<template>
  <el-dialog
    title="新建框架"
    :close-on-click-modal="false"
    width="520px"
    @close="closeDialog"
    :visible="creFraVisiable">

    <!-- content -->
    <el-form
      :model="form"
      :rules="rules"
      label-width="100px"
      ref="form"
      @submit.native.prevent>
      <el-form-item
        label="框架名称"
        prop="name">
        <el-input
          v-model="form.name"
          auto-complete="off"
          size="small">
        </el-input>
      </el-form-item>

      <el-form-item label="框架简介">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="5">
        </el-input>
      </el-form-item>

      <el-form-item label="框架类型">
        <el-radio v-model="frameType" label="1">TensorFlow</el-radio>
        <el-radio v-model="frameType" label="2">Spark</el-radio>
      </el-form-item>
    </el-form>

    <!-- footer -->
    <span
      slot="footer"
      class="dialog-footer">
      <el-button
        size="mini"
        @click="closeDialog">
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
  name: 'CreateFrame',

  props: {
    creFraVisiable: { type: Boolean, default: false },
  },

  data() {
    return {
      form: {
        name: '',
        description: '',
        type: '',
      },
      rules: {
        name: [
          { required: true, message: '请填写框架名称', trigger: 'blur' },
          { pattern: /^[a-z0-9-]+$/, message: '名称只能由小写字母、数字和 - 组成' },
        ],
      },
      frameType: '1',
    };
  },
  methods: {
    closeDialog() {
      this.resetForm();
      this.$emit('closeDialog');
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          this.$message({
          showClose: true,
          message: '此处调用提交表单接口',
          type: 'success'
        });
          return true;
        }
        return false;
      });
    },
    resetForm() {
      this.$refs.form.resetFields();
      this.form.description = '';
    },
  },
};
</script>

<style lang="scss">

</style>
