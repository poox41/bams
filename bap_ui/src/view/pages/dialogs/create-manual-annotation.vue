<template>
  <el-dialog :title="editTypeName + '标注任务'" :close-on-click-modal="false" width="520px" @close="close" :visible="isShow">

    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="标注名称" prop="name">
        <el-input v-model="form.name" auto-complete="off" size="small" placeholder="请输入标注名称">
        </el-input>
      </el-form-item>

      <el-form-item label="源数据地址" prop="sourceAddress">
        <el-input :disabled="editType === 'edit'" v-model="form.sourceAddress" auto-complete="off" size="small" placeholder="请输入源数据地址">
        </el-input>
      </el-form-item>

      <el-form-item label="输出地址" prop="targetAddress">
        <el-input :disabled="editType === 'edit'" v-model="form.targetAddress" auto-complete="off" size="small" placeholder="请输入数据输出地址">
        </el-input>
      </el-form-item>
      <el-form-item label="数据类型" prop="data_type">
        <el-radio-group v-model="form.data_type" :disabled="editType === 'edit'">
          <el-radio label="image">图片</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="标注类型" prop="type">
        <el-radio-group v-model="form.type" :disabled="editType === 'edit'">
          <el-radio label="img_detect">图片检索</el-radio>
        </el-radio-group>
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
  name: 'CreateManualAnnotation',

  props: {
    editType: { type: String, default: 'create' },
    currentItem: { type: Object, default: () => ({}) },
  },

  data() {
    return {
      form: {
        name: '',
        sourceAddress: '',
        targetAddress: '',
        data_type: 'image',
        type: 'img_detect'
      },
      rules: {
        name: [
          { required: true, message: '请填写标注名称', trigger: 'blur' },
          { pattern: /^[a-z0-9-]+$/, message: '名称只能由小写字母、数字和 - 组成' },
        ],
        sourceAddress: [
          { required: true, message: '请填写源数据地址', trigger: 'blur' },
        ],
        targetAddress: [
          { required: true, message: '请填写输出地址', trigger: 'blur' },
        ],
      },
      isShow: false,
      // mark_template: [] // 标注模板
    };
  },

  computed: {
    editTypeName() {
      return this.editType === 'create' ? '新建' : '编辑';
    },
  },

  watch: {
    currentItem: {
      immediate: true,
      handler(newData) {
        this.form.name = newData.name;
        this.form.sourceAddress = newData.source_path;
        this.form.targetAddress = newData.destination_path;
        newData.data_type ? this.form.data_type = newData.data_type : null;
        newData.type ? this.form.type = newData.type : null;
      },
    }
  },

  methods: {
    show() {
      this.isShow = true;
    },
    close() {
      this.resetForm();
      this.isShow = false;
      this.$emit('close');
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          console.log(this.form);
          const data = cloneDeep(this.form);
          this.$emit('create', data);
          this.isShow = false;
        }
      });
    },
    resetForm() {
      this.form.name = '';
      this.form.sourceAddress = '';
      this.form.targetAddress = '';
      this.$refs.form.resetFields();
    },
  },
};
</script>

<style>
</style>
