<template>
  <el-dialog class="creat_serving_box" :close-on-click-modal="false" :title="editTypeName + '服务'" width="580px" @close="close" :visible="showType">
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 服务名称 -->
      <el-form-item label="服务名称" prop="name">
        <el-input v-model="form.name" size="small" maxlength="45" placeholder="请输入服务名称">
        </el-input>
      </el-form-item>
      <el-form-item label="选择模型" prop="model_repo_id">
        <checkTableData :config="config" ref="checkTableData" @change="(v) => getValue(v,'model_repo_id')" />
      </el-form-item>
      <el-form-item label="模型版本" prop="model_version_id">
        <checkTableData :config="config1" listType="modelServing" ref="checkTableData1" @change="(v) => getValue(v,'model_version_id')" />
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input v-model="form.description" size="small" placeholder="请输入描述">
        </el-input>
      </el-form-item>
    </el-form>

    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="close">
        取 消
      </el-button>
      <el-button size="mini" type="primary" @click="submitForm" :loading="subLoading">
        保存
      </el-button>
    </span>

  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
// api
import TFservingService from '@/services/tf-serving.service';
import checkTableData from './check-table-data.vue';
import { annotationTypeFilter } from '../../filters/commen.filter';
import date from '../../../tools/date';

export default {
  name: 'CreateServing',
  props: {
    projects: { type: Array, default: () => { } },
    editType: { type: String, default: 'create' },
    editData: { type: Object, default: () => { } },
  },
  components: { checkTableData },
  data() {
    return {
      subLoading: false,
      showType: false,
      form: {
        name: '',
        model_repo_id: '',
        model_version_id: '',
        description: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入服务名称', trigger: 'change' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        model_repo_id: { required: true, message: '请输入模型名称', trigger: 'change' },
        model_version_id: { required: true, message: '请输入模型版本', trigger: 'change' },
      },
      currentVersionList: [],
    };
  },

  computed: {
    ...get('space/*'),

    editTypeName() {
      return this.editType === 'create' ? '新建' : '更新';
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
    config1() {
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
    }
  },

  methods: {
    getValue(v, name) {
      console.log(v, name);
      if (name === 'model_repo_id') {
        this.$refs.checkTableData1.clear();
        this.form.model_version_id = '';
      }
      this.form[name] = v.id;
    },
    show() {
      this.showType = true;
    },
    close() {
      this.resetForm();
      this.showType = false;
      this.$emit('close');
    },
    submitForm() {
      console.log(this.form);
      this.$refs.form.validate((valid) => {
        if (valid) {
          this.subLoading = true;
          TFservingService.create(this.space.id, this.form).then(() => {
            this.$message({
              showClose: true,
              message: '服务创建成功！',
              type: 'success'
            });
            this.$emit('create');
            this.close();
          }).finally(() => {
            this.subLoading = false;
          });
        }
        return false;
      });
    },
    resetForm() {
      this.$refs.form.resetFields();
      this.form = {
        name: '',
        model_repo_id: '',
        model_version_id: '',
        description: ''
      };
      this.$refs.checkTableData.clear();
      this.$refs.checkTableData1.clear();
    },
  },
};
</script>

<style lang="scss">
.creat_serving_box {
  .el-icon-arrow-up {
    height: 32px;
  }
  .el-input,
  .el-textarea {
    width: 280px !important;
  }
}
</style>
