<template>
  <el-dialog class="creat_train_box" :close-on-click-modal="false" title="新建训练" width="650px" @close="close" :visible="showType">
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 第一屏 -->
      <el-form-item class="form_one_box" v-show="showNumber === '0'">
        <!-- 名称 -->
        <el-form-item class="item_input" label="训练名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入训练名称" @blur="checkFirstPage" size="small">
          </el-input>
        </el-form-item>
        <!-- 数据集 -->
        <el-form-item class="item_input" label="数据集" prop="dataset_id">
          <el-select v-model="form.dataset_id" @change="checkFirstPage" size="small" placeholder="请选择数据集">
            <el-option v-for="(item, index) in configData.datasetList" :key="index" :label="item.name" :value="item.id">
            </el-option>
          </el-select>
        </el-form-item>
        <!-- 项目来源 -->
        <el-form-item label="项目来源" class="item_input" v-if="!configData.isShow">
          <el-select size="small" v-model="form.project_source_id" @change="checkFirstPage" placeholder="请选择项目来源">
            <el-option v-for="(item, index) in project_source" :key="index" :label="item.name" :value="item.id">
            </el-option>
          </el-select>
        </el-form-item>
        <!-- 选择项目 -->
        <el-form-item class="item_input" label="选择项目" prop="project_id" v-if="!configData.isShow && form.project_source_id === '0'">
          <el-select size="small" v-model="form.project_id" @change="checkFirstPage" placeholder="请选择项目">
            <el-option v-for="(item, index) in configData.projectList" :key="index" :label="item.name" :value="item.id">
            </el-option>
          </el-select>
        </el-form-item>
        <!-- 新建项目 -->
        <el-form-item class="item_input" label="新建项目" prop="project_name" v-if="!configData.isShow && form.project_source_id === '1'">
          <el-input v-model="form.project_name" @blur="checkFirstPage" placeholder="请输入项目名称" size="small">
          </el-input>
        </el-form-item>
        <!-- 算法 -->
        <el-form-item class="item_input" label="算法" required v-if="configData.isShow">
          <el-form-item class="long_select" prop="algorithm_id">
            <el-select size="small" v-model="form.algorithm_id" placeholder="请选择算法">
              <el-option v-for="(item, index) in configData.algorithmList" :key="index" :label="item.name" :value="item.id">
              </el-option>
            </el-select>
          </el-form-item>
          <!-- 版本号 -->
          <el-form-item class="short_select" prop="algorithm_version_id">
            <el-select v-model="form.algorithm_version_id" size="small" @change="changeDefaultCommand" placeholder="版本号">
              <el-option v-for="(item, index) in currentVersionList" :key="index" :label="item.name" :value="item.id">
              </el-option>
            </el-select>
          </el-form-item>
        </el-form-item>
        <!-- 优先级 -->
        <el-form-item class="item_input" label="优先级">
          <el-select v-model="form.priority_name" size="small" placeholder="请选择优先级">
            <el-option v-for="(item, index) in configData.priorityList" :key="index" :label="item.description" :value="item.name">
            </el-option>
          </el-select>
        </el-form-item>
      </el-form-item>
      <!-- 第二屏 -->
      <el-form-item class="form_two_box" v-show="showNumber === '1'">
        <!-- 资源配置 -->
        <el-form-item label="资源配置" class="rightSelect item_input">
          <el-form-item prop="container_configuration.cpu">
            <el-input size="small" placeholder="CPU" v-model="form.container_configuration.cpu">
              <template slot="append">核</template>
            </el-input>
          </el-form-item>
          <el-form-item prop="container_configuration.memory">
            <el-input size="small" placeholder="内存" v-model="form.container_configuration.memory">
              <template slot="append">G</template>
            </el-input>
          </el-form-item>
          <el-form-item prop="container_configuration.gpu">
            <el-input size="small" placeholder="GPU" v-model="form.container_configuration.gpu">
              <template slot="append">张</template>
            </el-input>
          </el-form-item>
        </el-form-item>
        <!-- 节点数量 -->
        <el-form-item class="item_input" label="节点数量" prop="container_number">
          <el-input placeholder="请输入worker数量" :disabled="!isDistributed" size="small" v-model="form.container_number">
            <template slot="append">worker</template>
          </el-input>
        </el-form-item>
        <!-- 运行命令 -->
        <el-form-item class="item_input" label="运行命令">
          <el-input type="textarea" v-model="form.run_command" placeholder="运行命令：">
          </el-input>
        </el-form-item>
      </el-form-item>
    </el-form>
    <!-- footer -->
    <div class="dialog-footer" slot="footer" v-if="showNumber === '0'">
      <el-button size="mini" @click="close">取 消</el-button>
      <el-button size="mini" type="primary" @click="nextPage" v-if="isFull">下一页</el-button>
      <el-button size="mini" type="primary" disabled v-else>下一页</el-button>
    </div>
    <div class="dialog-footer" slot="footer" v-if="showNumber === '1'">
      <el-button size="mini" @click="close">取 消</el-button>
      <el-button size="mini" type="primary" @click="prevPage">上一页</el-button>
      <el-button size="mini" type="primary" @click="clickSave">保 存</el-button>
      <el-button size="mini" type="warning" @click="clickRun">运 行</el-button>
    </div>
  </el-dialog>
</template>

<script>
import { cloneDeep } from 'lodash';

export default {
  name: 'CreateTrain',

  props: {
    configData: { type: Object, default: () => { } },
  },

  data() {
    return {
      showType: false,
      showNumber: '0',
      isDistributed: false, // 是否分布式
      isFull: false, // 第一页是否完全填写
      form: {
        name: '',
        dataset_id: '',
        algorithm_id: '',
        algorithm_version_id: '',
        dataset_file_path: '/dataset',
        output_result_path: '/result',
        run_command: '',
        action: '', // save: 保存操作； run: 运行操作
        container_configuration: {
          cpu: '',
          gpu: '',
          memory: '',
        },
        container_number: '1',
        framework_id: '', // 用户选择版本后该参数固定
        priority_name: 'dap-low-priority', // 优先级
        gpu_share: false,
        project_id: '', // 项目id
        project_source_id: '0', // 项目来源ID
        project_name: '', // 新建项目名称
      },
      project_source: [{
        id: '0',
        name: '从已有项目选择',
      }, {
        id: '1',
        name: '新建项目',
      }],
      rules: {
        name: [
          { required: true, message: '请输入训练名称', trigger: 'blur' },
          { pattern: /^[a-z0-9-]+$/, message: '名称只能由小写字母、数字和 - 组成' },
        ],
        'container_configuration.cpu': [
          { required: true, message: '请输入cpu数量', trigger: 'blur' },
          { pattern: /^[0-9]+(.[0-9]{1})?$/, message: '必须为数字，支持一位小数', trigger: 'blur' }
        ],
        'container_configuration.gpu': [
          { required: true, message: '请输入gpu数量', trigger: 'blur' },
          { pattern: /^[0-9]*$/, message: '必须为>0整数', trigger: 'blur' }
        ],
        'container_configuration.memory': [
          { required: true, message: '请输入内存数量', trigger: 'blur' },
          { pattern: /^[0-9]+(.[0-9]{1})?$/, message: '必须为数字，支持一位小数', trigger: 'blur' }
        ],
        container_number: [
          { required: true, message: '请输入节点数量', trigger: 'blur' },
          { pattern: /^[1-9]*$/, message: '必须为>1的整数', trigger: 'blur' }
        ],
        dataset_id: [
          { required: true, message: '请选择数据集', trigger: 'blur' },
        ],
        algorithm_id: [
          { required: true, message: '请选择算法', trigger: 'blur' },
        ],
        project_id: [
          { required: true, message: '请选择项目', trigger: 'blur' },
        ],
        project_name: [
          { required: true, message: '请填写项目名称', trigger: 'blur' },
          { pattern: /^[a-z0-9-]+$/, message: '名称只能由小写字母、数字和 - 组成' },
        ],
      },
      currentVersionList: [],
    };
  },

  watch: {
    'form.algorithm_id': {
      immediate: false,
      handler(newId, lidId) {
        if (newId !== lidId) {
          this.changeVersionList();
        }
      },
    },
    'configData.defCommand': {
      immediate: false,
      handler(str) {
        this.form.run_command = str;
        this.isDistributed = this.configData.isDistributed;
        // console.log(this.isDistributed);
      }
    },
  },

  methods: {
    show() {
      this.showType = true;
      this.checkFirstPage();
    },
    close() {
      this.showType = false;
      this.resetForm();
      this.$emit('close');
    },
    // 翻页
    nextPage() {
      this.showNumber = '1';
    },
    prevPage() {
      this.showNumber = '0';
    },
    clickRun() {
      this.form.action = 'run';
      this.submitForm();
    },
    clickSave() {
      this.form.action = 'save';
      this.submitForm();
    },
    // 检查第一页是否完全填写
    checkFirstPage() {
      if (this.form.name && this.form.dataset_id) {
        // console.log('base: ', this.form.name, this.form.dataset_id, this.form.algorithm_version_id);
        if (!this.configData.isShow) {
          // 算法版本新建
          if ((this.form.project_source_id === '0' && this.form.project_id) || (this.form.project_source_id === '1' && this.form.project_name)) {
            // console.log('isShow: ', this.form.project_id ||  this.form.project_name);
            this.isFull = true;
          } else {
            this.isFull = false;
          }
        }
        if (this.configData.isShow) {
          // 正常新建训练
          if (this.form.algorithm_version_id) {
            this.isFull = true;
          } else {
            this.isFull = false;
          }
        }
      } else {
        this.isFull = false;
      }
    },
    // 提交按钮
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const data = cloneDeep(this.form);
          this.$emit('create', data);
          this.showType = false;
        }
        return false;
      });
    },
    clearObject() {
      this.form.name = '';
      this.form.dataset_id = '';
      this.form.algorithm_id = '';
      this.form.algorithm_version_id = '';
      this.form.container_number = '1';
      this.form.project_id = '';
      this.form.container_configuration.cpu = '';
      this.form.container_configuration.gpu = '';
      this.form.container_configuration.memory = '';
      this.form.priority_name = 'dap-low-priority';
      this.showNumber = '0';
      this.form.project_source_id = '0'; // 项目来源ID
      this.form.project_name = ''; // 新建项目名称
      if (this.configData.isShow) {
        this.form.run_command = '';
      }
    },
    resetForm() {
      this.$refs.form.resetFields();
      this.showNumber = '0';
      this.form.project_source_id = '0'; // 项目来源ID
    },
    changeVersionList() {
      this.configData.algorithmList.forEach((element) => {
        if (this.form.algorithm_id === element.id) {
          this.currentVersionList = element.algorithm_versions;
          this.form.algorithm_version_id = '';
        }
      });
    },
    changeDefaultCommand() {
      this.currentVersionList.forEach((element) => {
        if (this.form.algorithm_version_id === element.id) {
          this.form.run_command = element.framework.command; // 版本选定后会出现默认的命令
          this.form.framework_id = element.framework_id; // 版本选定后获取framework id传给后端
          this.isDistributed = element.framework.is_distributed;
        }
      });
      this.checkFirstPage();
    },
    // gpushare 选择状态
    handleChecked(val) {
      this.form.gpu_share = val;
    },
  },
};
</script>

<style lang="scss">
.el-dialog {
  transform: translateY(-50%);
  top: 50% !important;
  margin-top: 0 !important;
}
.creat_train_box {
  .form_one_box,
  .form_two_box {
    .el-form-item__content {
      margin-left: 0 !important;
    }
    .item_input {
      margin-bottom: 22px !important;
      &:last-child {
        margin-bottom: 0px !important;
      }
      .el-form-item__content {
        margin-left: 140px !important;
      }
      .long_select {
        float: left;
        .el-form-item__content {
          margin-left: 0 !important;
        }
        .el-input {
          width: 200px !important;
        }
      }
      .short_select {
        width: 120px !important;
        margin-left: 10px;
        float: left;
        .el-form-item__content {
          margin-left: 0 !important;
        }
        .el-input {
          width: 120px !important;
        }
      }
      .el-textarea__inner {
        height: 100px !important;
      }
    }
  }
  .el-input,
  .el-textarea {
    width: 280px !important;
  }
  .rightSelect {
    margin-left: 0;
    .el-form-item {
      width: 100px !important;
      margin-left: 10px;
      float: left;
      &:first-child {
        margin-left: 0;
      }
      .el-input {
        width: 100px !important;
      }
      .el-form-item__content {
        margin-left: 0 !important;
      }
    }
    .el-input-group__append {
      padding: 0 10px;
    }
  }
  .el-dialog .el-dialog__body .el-form-item__label {
    margin-right: 0;
    padding-right: 40px;
  }
  .el-form-item__label {
    box-sizing: content-box;
    padding: 0;
  }
  .el-form-item__error {
    margin-left: 0 !important;
  }
}
.create_prject {
  display: inline;
  margin-left: 20px;
  color: #177ee8;
  cursor: pointer;
  &:hover {
    text-decoration: underline;
  }
}
</style>
