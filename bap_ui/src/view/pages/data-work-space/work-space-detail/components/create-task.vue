<!--
 * @Description: 创建标注任务
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-12 09:39:24
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-02-24 13:57:32
-->
<template>
  <el-dialog class="create-task" :close-on-click-modal="false" :title="typeName + '标注任务'" width="550px" @close="closeDialog" :visible="true">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="任务名称" prop="name">
        <el-input v-model="form.name" auto-complete="off" size="small" placeholder="请输入任务名称">
        </el-input>
      </el-form-item>
      <el-form-item label="数据类型" prop="data_type">
        <el-radio-group v-model="form.data_type" @change="dataTypeChange">
          <!-- <el-radio label="text">文本</el-radio> -->
          <el-radio label="image">图片</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="标注类型" prop="annotation_type">
        <el-radio-group v-model="form.annotation_type" v-if="form.data_type === 'image'">
          <el-radio label="img_detect">图片检测</el-radio>
          <el-radio label="img_classification">图片分类</el-radio>
          <el-radio label="text_detect">文本检测</el-radio>
        </el-radio-group>
        <el-radio-group v-model="form.annotation_type" v-else>
          <!-- <el-radio label="text_classification">文本分类</el-radio> -->
        </el-radio-group>
      </el-form-item>
      <div key="manager" v-if="taskType === 'collaboration'">
        <el-form-item label="任务负责人" prop="manager">
          <el-input v-model="form.manager" disabled placeholder="请输入任务负责人" size="small"></el-input>
        </el-form-item>
        <el-form-item label="协作人员" prop="workers" class="select-item">
          <el-select v-model="form.workers" value-key="id" filterable multiple placeholder="请选择协作人员" size="small" @change="changeWorker">
            <el-option
              v-for="item in workersList"
              :key="item.id"
              :label="item.username"
              :value="item">
            </el-option>
          </el-select>
        </el-form-item>
      </div>
    </el-form>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button size="mini" type="primary" @click="submitForm" :loading="submitLaoding">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import WorkSpaceService from '@/services/work-space.service';

export default {
  name: 'CreateTask',
  props: {
    taskType: { type: String, default: 'alone' },
    workspaceId: { type: String, default: '' }
  },

  data() {
    return {
      typeName: '创建',
      submitLaoding: false,
      form: {
        name: '',
        data_type: 'image',
        annotation_type: 'img_detect',
        workers: [],
      },
      rules: {
        name: [
          { required: true, message: '请输入任务名称', trigger: 'blur' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称支持中文、数字、英文字母和特殊字符，特殊字符仅支持._-' },
        ],
        data_type: [{ required: true, message: '请选择数据类型', trigger: 'change' }],
        annotation_type: [{ required: true, message: '请选择标注类型', trigger: 'change' }],
        manager: [{ required: true, message: '请输入负责人', trigger: 'blur' }],
        workers: [{ required: true, message: '请选择协作人员', trigger: 'blur' }],
      },
      workersList: [] // 协作人员列表
    };
  },
  created() {
    this.typeName = this.taskType === 'alone' ? '创建' : '创建协作';
    this.form.manager = this.userInfo.username;
    this.taskType === 'collaboration' && this.getUsernameList();
  },
  computed: {
    ...get('space/*'),
    ...get('auth/*'),
  },
  methods: {
    // 关闭
    closeDialog(isRefresh = false) {
      this.$emit('closeDialog', '', false, isRefresh);
    },
    // 获取协定人员列表
    getUsernameList() {
      WorkSpaceService.getWorkersList(this.space.id).then((res) => {
        this.workersList = res;
      });
    },
    // 选择协定人员
    changeWorker(value) {
      value.length && this.$refs.form.clearValidate('workers');
    },
    dataTypeChange(v) {
      this.form.annotation_type = v === 'text' ? 'text_classification' : 'img_detect';
    },
    // 提交
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        const workers = this.form.workers.map(worker => ({
          id: worker.id,
          username: worker.username
        }));
        const params = {
          ...this.form,
          task_type: this.taskType,
          data_workspace_id: this.workspaceId,
          manager: this.userInfo.username,
          workers
        };
        this.submitLaoding = true;
        WorkSpaceService.createAnnotation(this.space.id, params).then(() => {
          this.$message({
            showClose: true,
            message: this.taskType === 'alone' ? '标注任务创建成功！' : '协作标注任务创建成功！',
            type: 'success'
          });
          // 关闭弹框
          this.closeDialog(true);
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
  /deep/ .select-item .el-select .el-input {
    width: 280px !important;
  }
}
</style>

