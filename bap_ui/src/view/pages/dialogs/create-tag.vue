<!--
 * @Author: your name
 * @Date: 2022-01-05 13:35:15
 * @LastEditTime: 2022-01-19 10:16:53
 * @LastEditors: jingxinhang
 * @Description: 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 * @FilePath: \dap_ui\src\view\pages\dialogs\create-tag.vue
-->
<template>
  <el-dialog :close-on-click-modal="false" :title="editTypeName + '标签'" width="550px" class="creat_taggroup_box" :visible="creTagVisible" @close="closeDialog">
    <el-form :rules="rules" :model="form" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="标签名称" prop="label_name">
        <el-input v-model="form.label_name" auto-complete="off" size="small" placeholder="请输入标签名称" maxlength="45">
        </el-input>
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
import { cloneDeep } from "lodash";

export default {
  name: "CreateTag",

  props: {
    editType: { type: String, default: "create" },
    taggroup: { type: Object, default: () => [{}] },
    creTagVisible: { type: Boolean, default: false },
  },

  data() {


    return {
      baseUrl: "",
      form: {
        label_name: "",
      },
      rules: {
        label_name: [
          { required: true, message: "请输入标签名称", trigger: "blur" },
          {
            pattern: /^[a-zA-Z0-9-._\u4e00-\u9fa5]+$/,
            message: "名称只能由中英文(可大小写)、数字、. _ - 组成",
          },
        ],
      },
    };
  },
  watch: {
    taggroup: {
      immediate: true,
      handler(taggroup) {
        this.form.label_name = taggroup.label_name;
        this.form.id = taggroup.id;
      },
    },
  },
  computed: {
    ...get("space/*"),
    editTypeName() {
      return this.editType === "create" ? "创建" : "编辑";
    },
  },
  mounted() {},
  methods: {
    closeDialog() {
      this.resetForm();
      this.$emit("closeDialog");
    },
    resetForm() {
      this.$refs.form.resetFields();
      this.$refs.form.clearValidate();
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const dataset = cloneDeep(this.form);
          if (this.editType === "create") {
            this.$emit("createTag", dataset);
          } else {
            this.$emit("editTag", dataset);
          }
          return true;
        }
        return false;
      });
    },
  },
};
</script>

<style lang="scss">
.creat_taggroup_box {
  .el-input,
  .el-textarea {
    width: 280px !important;
  }
}
</style>
