<!--
 * @Description: 导入标签组
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-12 16:27:16
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-26 11:30:20
-->
<template>
  <el-dialog class="create-task" :close-on-click-modal="false" title="导入标签组" width="550px" @close="closeDialog" :visible.sync="tagsVisible">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="标签组名称" prop="label_group_name">
        <el-select v-model="form.label_group_name" filterable multiple placeholder="请选择标签组名称" size="small" popper-class="checkLabel">
          <el-option v-for="item in taggroups" :key="item.label_group_name" :label="item.label_group_name" :value="item.label_group_name">
          </el-option>
        </el-select>
      </el-form-item>
    </el-form>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button size="mini" type="primary" @click="submitForm" :loading="submitLaoding">确 定</el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import WorkSpaceService from '@/services/work-space.service';

export default {
  name: 'CreateTask',
  props: {
    annotationId: { type: String, default: '' },
  },
  data() {
    return {
      tagsVisible: false,
      submitLaoding: false,
      form: {
        label_group_name: [],
      },
      rules: {
        label_group_name: [{ required: true, message: '请选择标签组名称', trigger: 'change' }]
      },
      taggroups: []
    };
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    show() {
      this.tagsVisible = true;
      this.getTagsList();
    },
    // 关闭
    closeDialog() {
      this.$refs.form.resetFields();
      this.tagsVisible = false;
    },
    // 获取标签组列表
    getTagsList() {
      const data = {
        space_id: this.space.id
      };
      WorkSpaceService.getTagslist(data).then((res) => {
        this.taggroups = res.data;
      });
    },
    // 提交
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        console.log(this.form);
        this.submitLaoding = true;
        WorkSpaceService.importTagGroup(this.space.id, this.annotationId, this.form).then(() => {
          this.$message({
            showClose: true,
            message: '导入标签组成功！',
            type: 'success'
          });
          this.tagsVisible = false;
          this.$emit('closeDialog', '', false, true);
        }).finally(() => {
          this.submitLaoding = false;
        });
      });
    }
  }
};
</script>

<style lang="scss" scoped>
.create-task {
  .el-input {
    width: 280px !important;
  }
  /deep/ .el-select .el-input {
    width: 280px !important;
  }
}
.checkLabel {
  .el-select-dropdown__item {
    width: 280px;
  }
}
</style>

