<template>
  <el-dialog title="创建项目" class="create_algo" :close-on-click-modal="false" width="600px" @close="close" :visible="isShow">

    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="项目名称" prop="name">
        <el-input v-model="form.name" auto-complete="off" maxlength="45" size="small" placeholder="请输入项目名称">
        </el-input>
      </el-form-item>
      <el-form-item label="AI框架" prop="framework_id">
        <el-select size="small" clearable v-model="form.framework_id" placeholder="请选择AI框架" @change="changeAI">
          <el-option v-for="(item) in aiList" :key="item.id" :label="item.name" :value="item.id">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="项目类型" prop="project_type">
        <el-radio-group v-model="form.project_type" @change="changeType">
          <el-radio label="notebook">NoteBook</el-radio>
          <el-radio label="visualization">可视化开发</el-radio>
          <el-radio label="task">任务式开发</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="代码模板" prop="template_id" v-if="form.project_type === 'notebook'">
        <el-select size="small" :disabled="!form.framework_id" v-model="form.template_id" placeholder="请选择代码模板">
          <el-option label="不使用模版" value=""></el-option>
          <el-option v-for="(item) in tempList" :key="item.id" :label="item.name" :value="item.id">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="上传代码" prop="upload_id" v-if="form.project_type === 'task'">
        <el-upload class="upload-demo" action="#" :http-request="beforeUpload" :limit="1" :on-remove="handleRemove" accept=".zip">
          <el-button :disabled="!!form.upload_id" size="small"><i class="newiconfont icon-Upload"></i> 上 传</el-button>
          <div slot="tip" class="el-upload__tip">从代码项目根目录压缩的zip格式压缩包</div>
        </el-upload>
      </el-form-item>
      <!-- <el-form-item label="数据集" prop="dataset_id" v-if="form.project_type === 'notebook'">
        <el-cascader size="small" v-model="dataset" clearable :props="props" placeholder="请选择数据集" @change="checkDataSet"></el-cascader>
      </el-form-item> -->
      <el-form-item label="数据集" class="form-group-dataset" prop="dataset_name" v-if="form.project_type === 'notebook'">
        <el-form-item class="long_select">
          <el-select size="small" filterable v-model="form.dataset_name" @change="checkDataSet" placeholder="请选择数据集">
            <el-option v-for="(item) in datasetsList" :key="item.name" :label="item.name" :value="item.name">
            </el-option>
          </el-select>
        </el-form-item>
        <!-- 版本选择 -->
        <el-form-item class="short_select" prop="dataset_id">
          <el-select size="small" filterable v-model="form.dataset_id" placeholder="请选择版本">
            <el-option v-for="(item) in datasetsVersionList" :key="item.id" :label="item.name" :value="item.id">
            </el-option>
          </el-select>
        </el-form-item>
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input v-model="form.description" maxlength="512" auto-complete="off" size="small" placeholder="请输入描述">
        </el-input>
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
import { get } from 'vuex-pathify';

import AlgorithmService from '@/services/algorithm-new.service';
import { cloneDeep } from 'lodash';

export default {
  name: 'CreateAlgorithm',

  props: {
    editType: { type: String, default: 'create' },
    currentItem: { type: Object, default: () => ({}) },
  },

  data() {
    return {
      form: {
        name: '',
        description: '',
        framework_id: '',
        project_type: 'notebook',
        template_id: '',
        dataset_id: '',
        upload_id: '',
        dataset_name: ''
      },
      dataset: '',
      rules: {
        name: [
          { required: true, message: '请输入项目名称', trigger: 'blur' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        framework_id: { required: true, message: '请选择AI框架', trigger: 'change' },
        project_type: { required: true, message: '请选择项目类型', trigger: 'change' },
        // template_id: { required: true, message: '请选择代码模板', trigger: 'change' },
        upload_id: { required: true, message: '请上传代码', trigger: 'blur' },
        dataset_id: [{ required: true, message: '请选择版本', trigger: 'change' }],
        dataset_name: [{ required: true, message: '请选择数据集', trigger: 'change' }],
      },
      isShow: false,
      aiList: [],
      tempList: [],
      fileList: [],
      datasetsList: [],
      datasetsVersionList: []
    };
  },
  created() {
    this.initAI();
    this.initTemplate();
    this.initDataset();
  },
  computed: {
    editTypeName() {
      return this.editType === 'create' ? '新建' : '编辑';
    },
    ...get('space/*'),
  },

  methods: {
    async initAI() {

      const temp = await AlgorithmService.AIlist(this.space.id) || {};
      this.aiList = temp.data || [];
    },
    async initTemplate() {
      const temp = await AlgorithmService.templateList(this.space.id, this.form.framework_id) || {};
      this.tempList = temp.data || [];
    },
    show() {
      this.isShow = true;
    },
    changeAI() {
      this.form.template_id = '';
      this.initTemplate();
    },
    handleRemove() {
      this.form.upload_id = '';
    },
    changeType() {
      this.form.template_id = '';
      this.form.dataset_id = '';
      this.form.upload_id = '';
      this.$refs.form.clearValidate();
    },
    checkDataSet(v) {
      this.form.dataset_id = '';
      this.datasetsVersionList = [];
      this.getVersion(v);
    },
    async initDataset() {
      const temp = await AlgorithmService.getDatasets(this.space.id) || {};
      this.datasetsList = temp.data || [];
    },
    async getVersion(name) {
      const temp = await AlgorithmService.getDatasetsVersion(this.space.id, name) || {};
      this.datasetsVersionList = temp.data || [];
    },
    close() {
      this.resetForm();
      this.isShow = false;
      this.$emit('close');
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const data = cloneDeep(this.form);
          this.$emit('create', data);
          this.isShow = false;
        }
      });
    },
    resetForm() {
      this.form = {
        name: '',
        description: '',
        framework_id: '',
        project_type: 'notebook',
        template_id: '',
        dataset_id: '',
        upload_id: ''
      };
      this.dataset = '';
      this.$refs.form.resetFields();

    },
    async beforeUpload({ file }) {
      console.log(file);
      const data = await AlgorithmService.fileUpload(file.name, file, {
        headers: {
          'Content-Type': 'application/zip', // 关键
        }
      });
      this.form.upload_id = data.data.file_id;
    }
  },
};
</script>

<style lang="scss" scoped>
.create_algo {
  .el-input {
    width: 280px !important;
  }
  .el-upload__tip {
    margin-left: 35px;
    margin-top: 0;
  }
  .el-button {
    span {
      display: flex;
      align-items: center;
    }
  }
  /deep/ .el-select .el-input,
  /deep/ .el-input-number,
  /deep/ .el-input,
  /deep/ .el-textarea {
    width: 280px !important;
  }
  /deep/ .el-input-number .el-input__inner {
    text-align: left !important;
  }
  /deep/ .form-group-dataset .el-form-item__content:nth-child(2) {
    display: flex;
  }
  /deep/ .form-group-dataset .long_select .el-input {
    width: 150px !important;
    margin-right: 10px;
  }
  /deep/ .form-group-dataset .short_select .el-input {
    width: 120px !important;
  }
  /deep/ .form-group-dataset .el-form-item__error {
    margin-left: 0;
  }
}
</style>
