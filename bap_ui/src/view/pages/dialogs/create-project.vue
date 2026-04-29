<!--
 * @Description: 创建模型仓库
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-22 14:50:40
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-17 16:07:49
-->
<template>
  <el-dialog class="create-project" :close-on-click-modal="false" :title="typeName + '训练任务'" width="550px" @close="closeDialog" :visible="true">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="110px" ref="form" @submit.native.prevent>
      <el-form-item label="任务名称" prop="name">
        <el-input v-model="form.name" auto-complete="off" size="small" placeholder="请输入任务名称"></el-input>
      </el-form-item>
      <el-form-item label="模型开发项目" prop="algorithm_item" key="algorithm_item">
        <el-select v-model="form.algorithm_item" filterable value-key="id" @change="selectAlgorithm" placeholder="请选择模型开发项目" size="small">
          <el-option v-for="(item) in algorithmList" :key="item.id" :label="item.name" :value="item">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="AI 框架" prop="framework_name" key="framework_name">
        <el-input v-model="form.framework_name" disabled auto-complete="off" size="small" placeholder=""></el-input>
      </el-form-item>
      <el-form-item v-if="form.algorithm_item.project_type !== 'task'" label="算法版本" prop="algorithm_version_id" key="algorithm_version_id">
        <el-select v-model="form.algorithm_version_id" filterable placeholder="请选择算法版本" size="small">
          <el-option v-for="(item, index) in algorithmVersionList" :key="index" :label="item.name" :value="item.id">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="数据集" class="form-group-dataset" prop="dataset_name">
        <el-form-item class="long_select">
          <el-select size="small" filterable v-model="form.dataset_name" @change="selectDataset" placeholder="请选择数据集">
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
      <el-form-item label="启动命令" prop="run_command">
        <el-input v-model="form.run_command" auto-complete="off" size="small" placeholder="请输入启动命令"></el-input>
      </el-form-item>
      <el-form-item label="描述" prop="description" key="description">
        <el-input v-model="form.description" maxlength="512" type="textarea" resize="none" auto-complete="off" size="small" placeholder="请输入描述"></el-input>
      </el-form-item>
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
import ProjectService from '@/services/project.service'; // eslint-disable-line

export default {
  name: 'CreateProject',
  props: {
    editType: { type: String, default: 'create' },
    repoId: { type: String, default: '' },
  },
  data() {
    return {
      typeName: '新增',
      submitLaoding: false,
      form: {
        name: '', // 训练名称
        run_command: 'python3 train.py', // 运行命令
        algorithm_item: '', // 算法项目
        algorithm_id: '', // id
        algorithm_version_id: '', // 算法版本
        dataset_id: '', // 数据集ID
        framework_name: '',
        framework_id: '', // AI框架ID
        description: '', // 任务描述
        dataset_name: ''
      },
      algorithmList: [], // 算法项目列表
      algorithmVersionList: [], // 算法项目版本列表
      datasetsList: [], // 数据集列表
      datasetsVersionList: [], // 数据集 版本列表
      rules: {
        name: [
          { required: true, message: '请输入任务名称', trigger: 'blur' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        algorithm_item: [{ required: true, message: '请选择模型开发项目', trigger: 'change' }],
        framework_name: [{ required: true, message: '请选择AI 框架', trigger: 'blur' }],
        algorithm_version_id: [{ required: true, message: '请选择算法版本', trigger: 'change' }],
        dataset_id: [{ required: true, message: '请选择版本', trigger: 'change' }],
        dataset_name: [{ required: true, message: '请选择数据集', trigger: 'change' }],
        run_command: [{ required: true, message: '请输入启动命令', trigger: 'blur' }],
      }
    };
  },
  created() {
    this.typeName = this.editType === 'create' ? '创建' : '编辑';
    this.getAlgorithmlist(); // 项目列表
    this.getDatasetlist(); // 数据集列表
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    // 关闭
    closeDialog() {
      this.$emit('closeDialog', false);
    },
    // 获取算法项目列表
    getAlgorithmlist() {
      ProjectService.getAlgorithmlist(this.space.id).then((res) => {
        this.algorithmList = res.data;
      });
    },
    // 选定算法项目
    selectAlgorithm(val) {
      this.form.framework_id = val.framework_id;
      this.form.framework_name = val.framework_name;
      this.form.algorithm_id = val.id;
      this.form.algorithm_version_id = '';
      if (val.project_type !== 'task') {
        this.algorithmVersionList = [];
        this.getAlgorithmVersionlist(val.id);
      }
    },
    // 获取算法项目版本列表
    getAlgorithmVersionlist(algorithmId) {
      ProjectService.getAlgorithmVersionlist(this.space.id, algorithmId).then((res) => {
        this.algorithmVersionList = res.data;
      });
    },
    // 获取数据集列表
    getDatasetlist() {
      ProjectService.getDatasetlist(this.space.id).then((res) => {
        this.datasetsList = res.data;
      });
    },
    // 数据选择
    selectDataset(val) {
      this.form.dataset_id = '';
      this.datasetsVersionList = [];
      this.getDatasetVersionlist(val);
    },
    // 获取数据集版本列表
    getDatasetVersionlist(name) {
      ProjectService.getDatasetVersionlist(this.space.id, { name }).then((res) => {
        this.datasetsVersionList = res.data;
      });
    },
    // 提交
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        this.operateModel();
      });
    },
    operateModel() {
      this.submitLaoding = true;
      ProjectService.create(this.space.id, this.form).then(() => {
        this.$message({
          showClose: true,
          message: '训练任务创建成功！',
          type: 'success'
        });
        // 关闭弹框
        this.$emit('closeDialog', true);
      }).finally(() => {
        this.submitLaoding = false;
      });
    }
  }
};
</script>

<style lang="scss" scoped>
.create-project {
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

