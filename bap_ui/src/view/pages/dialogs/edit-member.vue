<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-02-15 13:59:57
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-02-25 09:47:10
-->
<template>
  <el-dialog title="编辑成员" :close-on-click-modal="false" width="500px" @close="close" @create="submitForm" :visible="showType" @open="open">
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 用户名 -->
      <el-form-item label="成员名称" prop="name">
        <el-input class="input_w" size="small" maxlength="45" v-model="form.name" placeholder="请输入用户名" disabled>
        </el-input>
      </el-form-item>
      <!-- 管理组 -->
      <el-form-item label="角色" prop="id">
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

export default {
  name: 'EditMember',
  props: {
    spaces: { type: Array, default: () => { } },
    usernameData: { type: Object, default: () => { } },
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
    };
  },
  created() {
    this.getRole();
  },
  computed: {
    name() {
      return this.usernameData.username;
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
      this.getRole();
    },
    init() {
      this.form.name = this.name;
      this.form.id = this.id;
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
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          this.$emit('editData', this.form);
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
