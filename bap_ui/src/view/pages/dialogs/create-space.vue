<template>
  <el-dialog class="create-space" :title="editTypeName + '项目组'" :close-on-click-modal="false" width="650px" @close="close" @create="submitForm" :visible="showType" @open="open">
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 用户名 -->
      <el-form-item label="项目组名称" prop="spaceName">
        <el-input class="input_w" v-model="form.spaceName" :disabled="editType" size="small" placeholder="请输入项目组名称">
        </el-input>
      </el-form-item>

      <!-- cpu -->
      <el-form-item label="CPU" prop="cpu">
        <el-input-number v-model="form.cpu" placeholder="请输入cpu" :precision='2' :min="1" :max="cpu" size="small" controls-position="right"></el-input-number><span class="unit">核</span><span class="remain">剩余 {{cpu}} 核</span>
      </el-form-item>
      <!-- memory -->
      <el-form-item label="内存" prop="memory">
        <el-input-number v-model="form.memory" placeholder="请输入内存" :precision='2' :min="1" :max="memory" size="small" controls-position="right"></el-input-number><span class="unit">G</span><span class="remain">剩余 {{memory}} G</span>
      </el-form-item>
      <!-- gpu -->
      <el-form-item label="GPU" prop="gpu">
        <el-input-number v-model="form.gpu" placeholder="请输入gpu" :min="0" :precision='0' :max="gpu" size="small" controls-position="right"></el-input-number><span class="unit">张</span><span class="remain">剩余 {{gpu}} 张</span>
      </el-form-item>
      <el-form-item label="任务数" prop="task_count">
        <el-input-number v-model="form.task_count" placeholder="请输入任务数" :min="0" :precision='0' size="small" controls-position="right"></el-input-number><span class="unit">个</span>
      </el-form-item>
      <el-form-item label="简称" prop="short_name">
        <el-input v-model="form.short_name" placeholder="请输入简称" :maxlength="45" size="small" />
      </el-form-item>
      <!-- 成员 -->
      <!-- <el-form-item label="成员">
        <el-input class="input_w" v-model="form.member" placeholder="请添加成员，成员之间使用,区分"></el-input>
      </el-form-item> -->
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
import ManageService from '@/services/manage.service';
import { cloneDeep } from 'lodash';

export default {
  name: 'CreateSpace',
  props: {
    editType: { type: Boolean, default: false },
    spaceData: { type: Object, default: () => { } },
  },

  data() {
    return {
      showType: false,
      form: {
        spaceName: '',
        gpu: 1,
        cpu: 1,
        memory: 1,
        task_count: 1,
        short_name: ''
      },
      rules: {
        spaceName: [
          { required: true, message: '请输入项目组名称', trigger: 'blur' },
          { pattern: /^[a-z]{1}[a-z0-9-]*$/, message: '名称只能由小写英文开头，包含字母、数字和-' },
        ],
        cpu: [
          { required: true, message: '请输入cpu数量', trigger: 'blur' },
          // { pattern: /^[0-9]*$/, message: '必须为整数', trigger: 'blur' }
        ],
        gpu: [
          { required: true, message: '请输入gpu数量', trigger: 'blur' },
          { pattern: /^[0-9]*$/, message: '必须为整数', trigger: 'blur' }
        ],
        memory: [
          { required: true, message: '请输入内存数量', trigger: 'blur' },
          // { pattern: /^[0-9]*$/, message: '必须为整数', trigger: 'blur' }
        ],
        task_count: [
          { required: true, message: '请输入任务数', trigger: 'blur' },
          { pattern: /^[0-9]*$/, message: '必须为整数', trigger: 'blur' }
        ],
        short_name: [
          { required: true, message: '请输入简称', trigger: 'change' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '简称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
      },
      config: {
        CPU: {},
        GPU: {},
        MEMORY: {}
      }
    };
  },

  computed: {
    editTypeName() {
      return this.editType ? '编辑' : '新建';
    },
    cpu() {
      const c_cpu = Math.round(this.spaceData.cpu) || 0;
      return this.config.CPU.config_value - this.config.CPU.used_value + c_cpu;
    },
    gpu() {
      const c_gpu = Math.round(this.spaceData.gpu) || 0;
      return this.config.GPU.config_value - this.config.GPU.used_value + c_gpu;
    },
    memory() {
      const c_memory = Math.round(this.spaceData.memory) || 0;
      return this.config.MEMORY.config_value - this.config.MEMORY.used_value + c_memory;
    }
  },

  watch: {
    spaceData: {
      immediate: true,
      deep: true,
      handler(newData) {
        if (newData) {
          this.form.spaceName = newData.name;
          this.form.cpu = Math.round(newData.cpu) || 1;
          this.form.gpu = Math.round(newData.gpu) || 0;
          this.form.memory = Math.round(newData.memory) || 1;
          this.form.task_count = Math.round(newData.task_count) || 1;
        }
      },
    }
  },

  methods: {
    async open() {
      const data = await ManageService.getResource();
      this.config = data.settings;
    },
    show() {
      this.showType = true;
    },
    close() {
      this.resetForm();
      this.$emit('close');
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const data = cloneDeep(this.form);
          this.$emit('create', data);
          this.close();
        }
        return false;
      });
    },
    resetForm() {
      this.form.spaceName = '';
      this.showType = false;
      this.$refs.form.resetFields();
    },
  },
};
</script>
<style lang="scss" scoped>
.create-space {
  /deep/ .el-select .el-input,
  /deep/ .el-input-number,
  /deep/ .el-input,
  /deep/ .el-textarea {
    width: 260px !important;
  }
  /deep/ .el-input-number .el-input__inner {
    text-align: left !important;
  }
  .unit {
    margin-left: 10px;
    display: inline-block;
    width: 20px;
  }
  .remain {
    margin-left: 10px;
    font-weight: 400;
    color: rgba(0, 0, 0, 0.45);
    font-size: 14px;
  }
}
</style>


