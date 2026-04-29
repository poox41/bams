<!--
 * @Description: 新建or修改模型压缩
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-24 14:27:56
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-06 10:26:05
-->
<template>
  <el-dialog :title="editTypeName + '压缩项目'" :close-on-click-modal="false" width="650px" @close="close" class="operate-compression" :visible="true">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="130px" ref="form" @submit.native.prevent>
      <el-form-item label="压缩项目名称" class="form-align" prop="name">
        <el-input v-model="form.name" auto-complete="off" size="small" :maxlength="46" placeholder="请输入压缩项目名称">
        </el-input>
      </el-form-item>
      <!-- <el-form-item
        class="form-align"
        label="压缩数据集"
        prop="model_name">
        <el-input
          v-model="form.model_name1"
          auto-complete="off"
          size="small"
          placeholder="请输入压缩数据集">
        </el-input>
      </el-form-item> -->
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
      <el-form-item label="选择模型" prop="model_repo_id">
        <checkTableData :config="config" ref="checkTableData" @change="(v) => getValue(v,'model_repo_id')" />
      </el-form-item>
      <el-form-item label="模型版本" prop="model_version_id">
        <checkTableData listType="modelCompress" :config="configVersion" ref="checkTableData1" @change="(v) => getValue(v,'model_version_id')" />
      </el-form-item>
      <!-- <el-form-item label="源模型算法框架" prop="compress_type">
        <el-select size="small" v-model="form.compress_type" placeholder="请选择源模型算法框架">
          <el-option
            v-for="(item) in []"
            :key="item.id"
            :label="item.name"
            :value="item.id">
          </el-option>
        </el-select>
      </el-form-item> -->
      <el-form-item size="small" label="压缩任务类型" prop="compress_type">
        <el-radio-group v-model="form.compress_type">
          <el-radio label="Edit">编辑</el-radio>
          <el-radio label="Interaction">交互</el-radio>
        </el-radio-group>
      </el-form-item>
    </el-form>

    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="close">
        取 消
      </el-button>
      <el-button size="mini" type="primary" :loading="submitLoading" @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import checkTableData from '../../dialogs/check-table-data.vue';
// eslint-disable-next-line
import ProjectService from '@/services/project.service';
import ModelCompression from '@/services/model-compression.service';
import { annotationTypeFilter } from '../../../filters/commen.filter';
import date from '../../../../tools/date';

export default {
  name: 'OperateCompression',
  components: { checkTableData },
  props: {
    editType: { type: String, default: 'create' },
  },
  data() {
    return {
      form: {
        name: '',
        dataset_id: '',
        dataset_name: '',
        model_repo_id: '',
        model_version_id: '',
        compress_type: ''
      },
      datasetsList: [], // 数据集列表
      datasetsVersionList: [], // 数据集 版本列表
      submitLoading: false,
      rules: {
        name: [
          { required: true, message: '请输入压缩项目名称', trigger: 'blur' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称支持中文、数字、英文字母和特殊字符，特殊字符仅支持._-' },
        ],
        dataset_id: [{ required: true, message: '请选择版本', trigger: 'change' }],
        dataset_name: [{ required: true, message: '请选择数据集', trigger: 'change' }],
        model_repo_id: [{ required: true, message: '请选择模型', trigger: 'blur' }],
        model_version_id: [{ required: true, message: '请选择模型版本', trigger: 'change' }],
        compress_type: [{ required: true, message: '请选择压缩任务类型', trigger: 'change' }]
      },
      isShow: false,
    };
  },
  computed: {
    ...get('space/*'),
    editTypeName() {
      return this.editType === 'create' ? '新建' : '编辑';
    },
    config() {
      const column = [{
        prop: 'model_name',
        label: '模型名称'
      }, {
        prop: 'model_type',
        label: '模型类型',
        formatter: (r, i, v) => annotationTypeFilter(v)
      }, {
        prop: 'version_count',
        label: '版本个数'
      }, {
        prop: 'desc',
        label: '简介'
      }, {
        prop: 'created_at',
        label: '创建时间',
        sortable: true,
        formatter: (r, i, v) => date.unixDate(v)
      }, {
        prop: 'username',
        label: '创建人'
      }];
      return {
        column, api: 'getModelV2', placeholder: '搜索模型名称', label: 'model_name'
      };
    },
    configVersion() {
      const column = [{
        prop: 'model_version',
        label: '版本号'
      }, {
        prop: 'ai_framework_type',
        label: 'AI框架',
      }, {
        prop: 'model_net',
        label: '模型网络'
      }, {
        prop: 'model_file_type',
        label: '模型文件格式',
        formatter: (r, i, v) => (v === 'origin' ? 'pytorch' : 'torchscript')
      }, {
        prop: 'model_accuracy',
        label: '准确度',
        formatter: (r, i, v) => {
          if (v === '' || v == null) {
            return '-';
          }
          return `${(v * 100).toFixed(2)}%`;
        }
      }, {
        prop: 'model_precision',
        label: '精确度',
        formatter: (r, i, v) => {
          if (v === '' || v == null) {
            return '-';
          }
          return `${(v * 100).toFixed(2)}%`;
        }
      }, {
        prop: 'desc',
        label: '描述',
      }];
      return {
        column, api: 'getModelVersionV2', placeholder: '搜索模型版本', params: this.form.model_repo_id, label: 'model_version'
      };
    },
  },
  created() {
    this.getDatasetlist();
  },
  methods: {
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
    getValue(v, name) {
      if (name === 'model_repo_id') {
        this.$refs.checkTableData1.clear();
        this.form.model_version_id = '';
      }
      this.form[name] = v.id;
    },
    close() {
      this.$emit('close', false);
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        this.createModelCompression();
      });
    },
    // 创建压缩任务
    createModelCompression() {
      this.submitLoading = true;
      ModelCompression.createCompression(this.space.id, this.form).then(() => {
        this.$message({
          showClose: true,
          message: '压缩项目创建成功！',
          type: 'success'
        });
        this.$emit('close', false);
        // this.close();
      }).finally(() => {
        this.submitLoading = false;
      });
    }
  },
};
</script>

<style lang="scss" scoped>
.operate-compression {
  /deep/ .el-select .el-input,
  /deep/ .form-align .el-input {
    width: 280px !important;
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
