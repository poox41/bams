<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-02-15 13:59:57
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-25 09:54:10
-->
<template>
  <el-dialog :title="`${editType === 'create' ? '新增': '编辑'}成员`" :close-on-click-modal="false" width="500px" @close="close" @create="submitForm" :visible="showType" @open="open">
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 用户名 -->
      <el-form-item label="成员名称" prop="name">
        <el-select filterable remote class="input_w" :remote-method="querySearch" @visible-change="visibleChange" size="small" :maxlength="45" v-model="form.name" placeholder="请输入用户名" :disabled="editType === 'edit'">
          <el-option v-for="item in options" :key="item.value" :label="item.label" :value="item.value">
          </el-option>
        </el-select>
      </el-form-item>
      <!-- 管理组 -->
      <el-form-item label="角色" prop="id" v-if="hasRole">
        <el-select size="small" v-model="role" placeholder="请选择角色" filterable>
          <el-option v-for="(item, index) in roleList" :key="index" :label="item.role_name" :value="item.id">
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
import MemberManageService from '@/services/member-manage.service';
import NewTenantService from '@/services/new-tenant.service';

export default {
  name: 'EditMember',
  props: {
    spaces: { type: Array, default: () => { } },
    usernameData: { type: Object, default: () => { } },
    editType: { type: String, default: () => '' },
    hasRole: { type: Boolean, default: true },
    tenantId: { type: String, default: () => '' },
  },

  data() {
    return {
      showType: false,
      form: {
        name: '',
        id: '',
      },
      roleList: [],
      rules: {
        name: [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        id: [
          { required: true, message: '请选择角色', trigger: 'blur' },
        ],
      },
      checkName: '',
      options: []
    };
  },
  created() {
    this.getRole();
    this.querySearch('');
  },
  computed: {
    name() {
      return this.usernameData.id;
    },
    id() {
      return this.usernameData.role_id;
    },
    role: {
      get() {
        return this.roleList.find(item => item.id === this.form.id) ? this.form.id : 2;
      },
      set(v) {
        this.form.id = v;
      }

    }
  },
  methods: {
    open() {
      this.init();
      // this.getRole();
    },
    init() {
      this.form.name = this.name;
      this.form.id = this.id || 2;
    },
    visibleChange(v) {
      !v && this.querySearch('');
    },
    async getRole() {

      const data = await MemberManageService.getRoleList() || {};
      this.roleList = data.data || [];
    },
    show() {
      this.showType = true;
    },
    close() {
      // this.resetForm();
      this.showType = false;
      this.$emit('close');
    },
    async querySearch(queryString) {
      let data = [];
      if (this.hasRole) {
        data = await NewTenantService.allRole(this.tenantId, queryString);
      } else {
        data = await MemberManageService.allRole(queryString);
      }

      const list = data || [];
      this.options = list.map(item => ({
        value: item.id,
        label: item.username
      }));
    },
    handleSelect(item) {
      this.checkName = item.id;

    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          console.log(this.form);
          const data = {
            id: this.form.id,
            name: this.form.name
          };
          if (this.editType === 'create') {
            this.$emit('createData', data);
          } else {
            this.$emit('editData', data);
          }

          this.showType = false;
        }
        return false;
      });
    },
    resetForm() {
      this.$refs.form.resetFields();
    },
  },
};
</script>

<style lang="scss">
.input_w {
  // width: 80% !important;
}
</style>
