<template>
  <el-dialog :title="editTypeName + '用户'" :close-on-click-modal="false" width="600px" @close="close" @create="submitForm" :visible="showType">
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 用户名 -->
      <el-form-item label="用户名" prop="username">
        <el-input class="input_w" size="small" v-model="form.username" placeholder="请输入用户名" :disabled="editType">
        </el-input>
      </el-form-item>
      <!-- 邮箱 -->
      <el-form-item label="邮箱" prop="email">
        <el-input class="input_w" size="small" v-model="form.email" placeholder="请输入邮箱" autocomplete="off">
        </el-input>
      </el-form-item>
      <!-- 密码 -->
      <el-form-item label="密码" prop="password" v-if="!editType">
        <el-input class="input_w" size="small" v-model="form.password" placeholder="请输入密码" show-password autocomplete="new-password">
        </el-input>
      </el-form-item>
      <!-- 管理组 -->
      <el-form-item label="管理组">
        <el-select size="small" v-model="form.platform_role" placeholder="选择管理组">
          <el-option v-for="(item, index) in ranks" :key="index" :label="item.name" :value="item.id">
          </el-option>
        </el-select>
      </el-form-item>
    </el-form>

    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="close">
        取 消
      </el-button>
      <el-button size="mini" type="primary" @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { cloneDeep } from 'lodash';

export default {
  name: 'CreateUsername',
  props: {
    spaces: { type: Array, default: () => { } },
    ranks: { type: Array, default: () => { } },
    editType: { type: Boolean, default: false },
    usernameData: { type: Object, default: () => { } },
  },

  data() {
    return {
      showType: false,
      form: {
        username: '',
        email: '',
        password: '',
        platform_role: this.ranks[1].id,
      },
      rules: {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          { pattern: /^[a-zA-Z0-9-]+$/, message: '名称由大小写字母、数字和 - 组成' },
        ],
        email: [
          { required: true, message: '请输入邮箱', trigger: 'blur' },
          { pattern: /^([a-zA-Z0-9_-])+@([a-zA-Z0-9_-])+(\.[a-zA-Z0-9_-])+/, message: '请输入正确的邮箱' },
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          // { pattern: /^(?=.*\d)(?=.*[a-zA-Z])(?=.*[~!@#$%^?\-_&*])[\da-zA-Z~!@#$%^?\-_&*]{6,16}$/, message: '必须由6-16位字母，数字，特殊符号(~-_!?@#$%^&*)组成' },
          { pattern: /^[a-zA-Z0-9]+$/, message: '密码只能由大小写字母、数字组成' },
        ],
      },
    };
  },

  computed: {
    editTypeName() {
      return this.editType ? '编辑' : '新建';
    },
  },

  watch: {
    usernameData: {
      deep: true,
      immediate: true,
      handler(newData) {
        if (newData && this.editType) {
          this.form.username = newData.username;
          this.form.email = newData.email;
          this.form.platform_role = newData.platform_role;
        }
      },
    }
  },

  methods: {
    show() {
      this.showType = true;
    },
    close() {
      this.resetForm();
      this.showType = false;
      this.$emit('close');
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const data = cloneDeep(this.form);
          this.$emit('create', data);
          this.showType = false;
        }
        return false;
      });
    },
    resetForm() {
      this.$refs.form.resetFields();
      this.form.username = '';
      this.form.email = '';
      this.form.password = '';
      this.form.platform_role = this.ranks[1].id;
    },
  },
};
</script>

<style lang="scss">
.input_w {
  width: 80% !important;
}
</style>
