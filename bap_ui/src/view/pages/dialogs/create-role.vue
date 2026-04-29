<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-15 15:39:38
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-23 17:29:14
-->

<template>
  <el-dialog :close-on-click-modal="false" :title="editTypeName + '角色'" width="600px" class="creat_taggroup_box" :visible="creTagVisible" @close="closeDialog">
    <el-form :rules="rules" :model="form" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="角色名称" prop="role_name">
        <el-input v-model="form.role_name" auto-complete="off" size="small" placeholder="请输入角色名称" maxlength="45" :disabled="form.id==2?true:false">
        </el-input>
      </el-form-item>
      <el-form-item label="是否启用" prop="is_available">
        <el-switch v-model="form.is_available" active-color="#13ce66" inactive-color="#a9a9a9" :disabled="form.id==2?true:false">
        </el-switch>
      </el-form-item>
      <el-form-item class="item" label="菜单权限" prop="permission_ids">
        <div style="margin-left:35px">
          <el-tree ref="tree" :check-strictly="isstrict" :data="permissionTree" :default-checked-keys="rolePermission"
            :default-expanded-keys="rolePermission" show-checkbox node-key="id" @check="onCheckChanged">
            <span slot-scope="{node,data}">
              {{ node.label }}
              <template v-if="data.id === fileManagementKey">
                <el-radio-group v-model="form.mode" class="file-mode">
                  <el-radio :label="readonly">只读</el-radio>
                  <el-radio :label="readwrite">读写</el-radio>
                </el-radio-group>
              </template>
            </span>
          </el-tree>
        </div>
      </el-form-item>
    </el-form>
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button size="mini" type="primary" @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from "vuex-pathify";
import { cloneDeep } from 'lodash';
import RoleService from '@/services/rolemanage.service';

const fileManagementKey = "1-1-1";
const readonly = "readonly";
const readwrite = "readwrite";

export default {
  name: "CreateTaggroup",

  props: {
    editType: { type: String, default: "create" },
    creTagVisible: { type: Boolean, default: false },
    roleDetail: { type: Object, default: () => [] },
    rolePermission: { type: Array, default: () => [] },
  },

  data() {
    return {
      fileManagementKey,
      readonly,
      readwrite,
      isstrict: true,
      permissionTree: [],
      baseUrl: "",
      form: {
        role_name: "",
        is_available: true,
        permission_ids: [],
        id: '',
        mode: readwrite,
      },
      rules: {
        role_name: [
          { required: true, message: "请输入角色名称", trigger: "blur" },
          {
            pattern: /^[a-zA-Z0-9-._\u4e00-\u9fa5]+$/,
            message: "名称只能由中英文(可大小写)、数字、. _ - 组成",
          },
        ],
      },
    };
  },
  watch: {
    creTagVisible: {
      handler(isshow) {
        this.$nextTick(() => {
          this.isstrict = !isshow;
        });

      }
    },
    roleDetail: {
      immediate: true,
      handler(roleDetail) {
        this.form.role_name = roleDetail.role_name;
        this.form.is_available = roleDetail.is_available;
        this.form.permission_ids = roleDetail.is_available;
        this.form.id = roleDetail.id;
        this.form.mode = roleDetail.mode || readwrite;
      },
    },
  },
  computed: {
    ...get("space/*"),
    editTypeName() {
      return this.editType === "create" ? "创建" : "编辑";
    },
  },
  created() {
    this.getPermission();
  },
  methods: {
    getPermission() {
      this.isstrict = true;
      RoleService.getPermission().then((res) => {
        // this.permissionTree = res.data;
        for (let i = 0; i < res.data.length; i += 1) {
          this.permissionTree.push({
            id: res.data[i].id,
            label: res.data[i].name
          });
          if (res.data[i].menu.length !== 0) {
            this.permissionTree[i].children = [];
          }
          for (let j = 0; j < res.data[i].menu.length; j += 1) {
            this.permissionTree[i].children.push({
              id: res.data[i].menu[j].id,
              label: res.data[i].menu[j].name
            });
            if (res.data[i].menu[j].button.length !== 0) {
              this.permissionTree[i].children[j].children = [];
            }
            for (let k = 0; k < res.data[i].menu[j].button.length; k += 1) {
              this.permissionTree[i].children[j].children.push({
                id: res.data[i].menu[j].button[k].id,
                label: res.data[i].menu[j].button[k].name
              });
            }
          }
        }
      });
    },
    closeDialog() {
      this.resetForm();
      this.$emit("closeDialog");
    },
    resetForm() {
      this.$refs.form.resetFields();
      this.$refs.form.clearValidate();
    },
    submitForm() {
      const a = this.$refs.tree.getHalfCheckedKeys();
      const b = this.$refs.tree.getCheckedKeys();
      this.form.permission_ids = a.concat(b);
      //  this.form.permission_ids.concat(this.$refs.tree.getHalfCheckedKeys());
      if (this.form.permission_ids.length === 0) {
        this.$message({
          showClose: true,
          message: '权限不能为空！',
          type: 'warning'
        });
      } else {
        this.$refs.form.validate((valid) => {
          if (valid) {
            // 判断用户进行的是增加操作还是编辑操作
            const role = cloneDeep(this.form);
            if (this.editType === 'create') {
              this.$emit("createRole", role);
            } else {
              this.$emit('editRole', role);
            }
            return true;
          }
          return false;
        });
      }
    },
  }
};
</script>

<style lang="scss">
.creat_taggroup_box {
  .el-input,
  .el-textarea {
    width: 280px !important;
  }
}
.el-checkbox__inner {
  margin-right: 5px;
}

.file-mode {
  display: flex;
  margin-left: 10px;
  .el-radio{
    margin: 0 8px;
  }
}

// .item{
//   display:flex;
//   align-items: stretch;
// }
// .item .el-form-item__label{
//   height: 100%;
// }
// .item .el-form-item__content{
//   margin-left: 0 !important;
// }
</style>

