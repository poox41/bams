<template>
  <el-dialog :close-on-click-modal="false" :title="editTypeName + '标签组'" width="550px" class="creat_taggroup_box" :visible="creTagVisible" @close="closeDialog">
    <el-form :rules="rules" :model="form" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="标签组名称" prop="label_group_name">
        <el-input
          v-model="form.label_group_name"
          auto-complete="off"
          size="small"
          placeholder="请输入标签组名称"
          maxlength="45"
        >
        </el-input>
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input
          v-model="form.description"
          auto-complete="off"
          size="small"
          placeholder="请输入描述"
          maxlength="512"
        >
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
import { cloneDeep } from 'lodash';

export default {
  name: "CreateTaggroup",

  props: {
    editType: { type: String, default: "create" },
    taggroup: { type: Object, default: () => [{}] },
    creTagVisible: { type: Boolean, default: false },
  },

  data() {
    return {
      baseUrl: "",
      form: {
        label_group_name: "",
        description: "",
      },
      rules: {
        label_group_name: [
          { required: true, message: "请输入标签组名称", trigger: "blur" },
          {
            pattern: /^[a-zA-Z0-9-._\u4e00-\u9fa5]+$/,
            message: "名称只能由中英文(可大小写)、数字、. _ - 组成",
          },
        ],
        // description: [
        //   { required: true, message: "请输入描述", trigger: "blur" },
        // ],
      },
    };
  },
  watch: {
    taggroup: {
      immediate: true,
      handler(taggroup) {
        this.form.description = taggroup.description;
        this.form.label_group_name = taggroup.label_group_name;
      },
    },
  },
  computed: {
    ...get("space/*"),
    editTypeName() {
      return this.editType === "create" ? "创建" : "修改";
    },
  },
  mounted() { },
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
          // 判断用户进行的是增加操作还是删除操作
          const dataset = cloneDeep(this.form);
          //   dataset.dataset_file_path = this.$refs.selectTree.val;
          // if (this.editType === 'create') {
          this.$emit("createTag", dataset);
          // } else {
          //   this.$emit('editDat', dataset, this.dataset.id);
          // }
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
