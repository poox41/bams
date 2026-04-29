<template>
  <el-dialog
    title="修改密码"
    :close-on-click-modal="false"
    width="600px"
    @close="close"
    @create="submitForm"
    :visible="showType">
    <el-form
      :model="form"
      :rules="rules"
      label-width="100px"
      ref="form"
      @submit.native.prevent>
      <!-- 旧密码 -->
      <el-form-item label="旧密码" prop="passwordOld">
        <el-input
          class="input_w"
          type="password"
          size="small"
          v-model="form.passwordOld"
          placeholder="请输入当前密码">
        </el-input>
      </el-form-item>
      <!-- 新密码 -->
      <el-form-item label="新密码" prop="password">
        <el-input
          class="input_w"
          type="password"
          size="small"
          v-model="form.password"
          placeholder="请输入新密码">
        </el-input>
      </el-form-item>
      <!-- 二次密码 -->
      <el-form-item label="确认密码" prop="passwordTwo">
        <el-input
          class="input_w"
          type="password"
          size="small"
          v-model="form.passwordTwo"
          placeholder="请再次输入新密码">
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
        @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
export default {
  name: 'CreateUsername',

  data() {
    return {
      showType: false,
      form: {
        passwordOld: '',
        password: '',
        passwordTwo: '',
      },
      rules: {
        passwordOld: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { pattern: /^[a-z0-9]+$/, message: '密码由小写字母和数字组成' },
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { pattern: /^[a-z0-9]+$/, message: '密码由小写字母和数字组成' },
        ],
        passwordTwo: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { pattern: /^[a-z0-9]+$/, message: '密码由小写字母和数字组成' },
        ],
      },
    };
  },

  methods: {
    show() {
      this.showType = true;
    },
    close() {
      this.resetForm();
      this.showType = false;
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          if (this.checkPassword()) {
            this.$emit('updatePassword', this.form);
            this.close();
          } else {
            this.$message({
              showClose: true,
              message: '两次密码不一致，请重新输入！',
              type: 'error',
            });
            this.form.password = '';
            this.form.passwordTwo = '';
          }
        }
        return false;
      });
    },
    checkPassword() {
      return this.form.password === this.form.passwordTwo;
    },
    resetForm() {
      this.$refs.form.resetFields();
    },
  },
};
</script>

<style lang="scss">
.input_w{
  width: 80% !important;
}
</style>
