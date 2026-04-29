<template>
  <el-dialog class="creat_mirror_box" :close-on-click-modal="false" :title="editTypeName + '镜像打包任务'" width="580px" @close="close" :visible="showType">
    <el-progress :percentage="percentage" color="#217EF2" :show-text="false" />
    <el-steps :active="active" finish-status="success" simple>
      <el-step title="配置仓库信息"></el-step>
      <el-step title="配置任务信息"></el-step>
    </el-steps>
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 服务名称 -->
      <div v-if="active === 1">
        <el-form-item label="任务名称" prop="name">
          <el-input v-model="form.name" size="small" maxlength="45" placeholder="请输入任务名称">
          </el-input>
        </el-form-item>
        <el-form-item label="仓库地址" prop="registry_url" v-if="active === 1">
          <el-input v-model="form.registry_url" size="small" maxlength="45" placeholder="请输入仓库地址">
          </el-input>
        </el-form-item>
        <el-form-item label="仓库账号" prop="registry_username" v-if="active === 1">
          <el-input v-model="form.registry_username" size="small" maxlength="45" placeholder="请输入仓库账号">
          </el-input>
        </el-form-item>
        <el-form-item label="仓库密码" prop="registry_password" v-if="active === 1">
          <el-input v-model="form.registry_password" size="small" type="password" maxlength="45" placeholder="请输入仓库密码">
          </el-input>
        </el-form-item>
      </div>
      <div v-else>
        <el-form-item label="镜像名称" prop="image_name" v-if="active === 2">
          <el-input v-model="form.image_name" size="small" maxlength="45" placeholder="镜像名称">
          </el-input>
        </el-form-item>
        <el-form-item label="镜像版本" prop="image_version" v-if="active === 2">
          <el-input v-model="form.image_version" size="small" maxlength="45" placeholder="镜像版本">
          </el-input>
        </el-form-item>
        <el-form-item label="选择模型" prop="model_repo_id">
          <checkTableData :config="config" ref="checkTableData" @change="(v) => getValue(v,'model_repo_id')" />
        </el-form-item>
        <el-form-item label="模型版本" prop="model_version_id">
          <checkTableData :config="config1" ref="checkTableData1" @change="(v) => getValue(v,'model_version_id')" />
        </el-form-item>
        <el-form-item v-if="isShow" label="推理框架" prop="predict_framework">
          <el-select v-model="form.predict_framework" size="small">
            <el-option v-for="(item) in predictFrameworkList" :key="item" :label="item" :value="item"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" size="small" placeholder="请输入描述">
          </el-input>
        </el-form-item>
      </div>
    </el-form>

    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="prev" class="prev" v-if="active === 2">
        上一步
      </el-button>
      <el-button size="mini" @click="close">
        取 消
      </el-button>
      <el-button size="mini" :loading="nexting" type="primary" @click="next" v-if="active === 1">
        下一步
      </el-button>
      <el-button size="mini" type="primary" @click="submitForm" :loading="subLoading" v-else>
        确 认
      </el-button>
    </span>

  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import tools from '@/tools'; // eslint-disable-line
import Base64 from 'base-64';
// api
import MirrorService from '@/services/mirror.service';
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
      active: 1,
      subLoading: false,
      showType: false,
      nexting: false,
      model_repo_id: {},
      model_version_id: {},
      form: {
        name: '',
        model_repo_id: '',
        model_version_id: '',
        description: '',
        registry_url: '',
        registry_username: '',
        registry_password: '',
        image_name: '',
        image_version: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入任务名称', trigger: 'change' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        registry_url: { required: true, message: '请输入仓库地址', trigger: 'change' },
        registry_username: { required: true, message: '请输入仓库账号', trigger: 'change' },
        registry_password: { required: true, message: '请输入仓库密码', trigger: 'change' },
        image_name: [{ required: true, message: '请输入镜像名称', trigger: 'change' }, { pattern: /^[a-zA-Z0-9/]{1}[_a-zA-Z0-9-/]*$/, message: '名称只能由英文大小写、数字/_-组成，且英文、数字或/开头' }],
        image_version: [{ required: true, message: '请输入镜像版本', trigger: 'change' }, { pattern: /^[a-zA-Z0-9]{1}[a-zA-Z0-9-.]*$/, message: '名称只能由英文大小写、数字.-组成，且英文或数字开头' }],
        model_repo_id: { required: true, message: '请输入模型名称', trigger: 'change' },
        model_version_id: { required: true, message: '请输入模型版本', trigger: 'change' },
        predict_framework: { required: true, message: '请选择推理框架', trigger: 'change' },
      },
      currentVersionList: [],
      predictFrameworkList: ['triton-amd64', 'triton-arm64', 'triton-dce-arm64']
    };
  },

  computed: {
    ...get('space/*'),
    percentage() {
      return this.active * 50;
    },
    editTypeName() {
      return this.editType === 'create' ? '创建' : '更新';
    },
    isShow() {
      return !window.__POWERED_BY_QIANKUN__ // eslint-disable-line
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
        column, api: 'getModelV2', placeholder: '搜索模型名称', label: 'model_name',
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
    prev() {
      this.active = 1;
    },
    next() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          this.nexting = true;
          const {
            name,
            registry_url,
            registry_username,
            registry_password
          } = this.form;
          const iv = tools.utils.randomWord(false, 16);
          const password = tools.utils.randomEncrypt(registry_password, iv);
          const passEncrypt = JSON.stringify({
            password,
            iv,
          });
          const registry_enpassword = Base64.encode(passEncrypt);
          const data = {
            name,
            registry_url,
            registry_username,
            registry_password: registry_enpassword
          };
          MirrorService.checkMirror(this.space.id, data).then(() => {
            this.$message({
              showClose: true,
              message: '校验成功！',
              type: 'success'
            });
            this.active = 2;
            this.$nextTick(() => {
              this.$refs.form.clearValidate();
              console.log(this.$refs);
              this.$refs.checkTableData.chooseData = this.model_repo_id;
              this.$refs.checkTableData1.chooseData = this.model_version_id;
            });

          }).finally(() => {
            this.nexting = false;

          });

        }
        return false;
      });

    },
    getValue(v, name) {
      this.form[name] = v.id;
      this[name] = v;
    },
    show() {
      this.showType = true;
    },
    close() {
      this.resetForm();
      this.model_repo_id = {};
      this.model_version_id = {};
      this.showType = false;
      this.$emit('close');
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          this.subLoading = true;
          const formData = JSON.parse(JSON.stringify(this.form));
          const iv = tools.utils.randomWord(false, 16);
          const password = tools.utils.randomEncrypt(formData.registry_password, iv);
          const passEncrypt = JSON.stringify({
            password,
            iv,
          });
          const registry_enpassword = Base64.encode(passEncrypt);
          formData.registry_password = registry_enpassword;
          if (window.__POWERED_BY_QIANKUN__) { // eslint-disable-line
            delete formData.predict_framework;
          }
          MirrorService.create(this.space.id, formData).then(() => {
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
      this.active = 1;
      this.$refs.form.resetFields();
      this.form = {
        name: '',
        model_repo_id: '',
        model_version_id: '',
        description: '',
        registry_url: '',
        registry_username: '',
        registry_password: '',
        image_name: '',
        image_version: ''
      };
      if (this.active === 2) {
        this.$refs.checkTableData.clear();
        this.$refs.checkTableData1.clear();
      }

    },
  },
};
</script>

<style lang="scss">
.creat_mirror_box {
  .el-progress-bar__outer {
    height: 1px !important;
  }
  .el-steps--simple {
    background: #fff;
  }
  .el-step__head {
    height: auto;
  }
  .el-step {
    margin-bottom: 10px;
  }
  .el-step.is-simple .el-step__arrow::before {
    -webkit-transform: rotate(-45deg) translateY(-3px);
    transform: rotate(-45deg) translateY(-3px);
    -webkit-transform-origin: 0 0;
    transform-origin: 0 0;
  }
  .el-step.is-simple .el-step__arrow::after {
    -webkit-transform: rotate(45deg) translateY(3px);
    transform: rotate(45deg) translateY(3px);
    -webkit-transform-origin: 100% 100%;
    transform-origin: 100% 100%;
  }
  .el-step.is-simple .el-step__arrow::after,
  .el-step.is-simple .el-step__arrow::before {
    height: 10px;
  }
  .el-icon-arrow-up {
    height: 32px;
  }
  .el-input,
  .el-textarea {
    width: 280px !important;
  }
  .el-dialog .el-dialog__body {
    padding: 0;
    padding-bottom: 30px;
  }
  .el-form {
    padding: 0 60px 0 40px;
  }
  .prev {
    float: left;
  }
}
</style>
