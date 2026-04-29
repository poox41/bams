<template>
  <el-dialog class="creat_tenant" :close-on-click-modal="false" :title="editTypeName + '租户'" width="580px" @close="close" :visible="showType">
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 服务名称 -->
      <el-form-item label="租户名称" prop="name">
        <el-input v-model="form.name" size="small" maxlength="45" placeholder="请输入租户名称">
        </el-input>
      </el-form-item>
      <el-form-item label="简称" prop="short_name">
        <el-input v-model="form.short_name" size="small" maxlength="45" placeholder="请输入简称">
        </el-input>
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input v-model="form.description" type="textarea" :row="5" size="small" placeholder="请输入描述">
        </el-input>
      </el-form-item>
    </el-form>

    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="close">
        取 消
      </el-button>
      <el-button size="mini" type="primary" @click="submitForm" :loading="subLoading">
        保存
      </el-button>
    </span>

  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
// api
import NewTenant from '@/services/new-tenant.service';

export default {
  name: 'CreateServing',
  props: {
    projects: { type: Array, default: () => { } },
    editType: { type: String, default: 'create' },
    editData: { type: Object, default: () => { } },
  },
  data() {
    return {
      subLoading: false,
      showType: false,
      form: {
        name: '',
        short_name: '',
        description: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入租户名称', trigger: 'change' },
          { pattern: /^[a-z]{1}[a-z0-9-]*$/, message: '名称只能由小写英文开头，包含字母、数字和-' },
          { pattern: /^.{4,45}$/, message: '最少输入4个字符' },
        ],
        short_name: [{ required: true, message: '请输入简称', trigger: 'change' }, { pattern: /^.{4,45}$/, message: '最少输入4个字符' }],
      },
      currentVersionList: [],
    };
  },

  computed: {
    ...get('space/*'),

    editTypeName() {
      return this.editType === 'create' ? '新建' : '更新';
    },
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
          this.subLoading = true;
          NewTenant.addTenant(this.form).then(() => {
            this.$message({
              showClose: true,
              message: '租户创建成功！',
              type: 'success'
            });
            this.$emit('create');
            this.close();
          }).finally(() => {
            this.subLoading = false;
          });
        }
        return false;
      });
    },
    resetForm() {
      this.$refs.form.resetFields();
      this.form = {
        name: '',
        short_name: '',
        description: ''
      };
    },
  },
};
</script>

<style lang="scss">
.creat_tenant {
  .el-icon-arrow-up {
    height: 32px;
  }
  .el-input,
  .el-textarea {
    width: 280px !important;
  }
}
</style>
