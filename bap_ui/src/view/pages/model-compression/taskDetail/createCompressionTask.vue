<!--
 * @Description: 新建压缩任务
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-29 15:54:24
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-26 10:12:15
-->
<template>
  <div class="create-compression-task">
    <el-form :model="form" :rules="rules" label-width="100px" label-position="top" ref="form" @submit.native.prevent>
      <div class="create-version-content">
        <p class="content-title">交互模式设定</p>
        <el-form-item label="压缩策略" prop="strategy"  key="strategy">
          <el-radio-group v-model="form.strategy" @change="changeStrategy">
            <el-radio v-for="item in strategyList" :key="item.label" :label="item.label">{{item.name}}</el-radio>
            <!-- <el-radio label="pruning">剪枝</el-radio> -->
            <!-- <el-radio label="distilling">蒸馏</el-radio> -->
          </el-radio-group>
        </el-form-item>
        <!-- <el-form-item label="压缩脚本" prop="model_source" key="model_source">
          <el-select v-model="form.model_source" placeholder="请选择压缩脚本" size="small">
            <el-option v-for="(item) in []" :key="item.name" :label="item.name" :value="item.type">
            </el-option>
          </el-select>
        </el-form-item> -->
        <el-form-item label="待压缩版本" prop="parentItem" key="parentItem">
          <el-select v-model="form.parentItem" value-key="id" placeholder="请选择待压缩版本" clearable size="small" @change="changeOriginVersion">
            <el-option v-for="(item) in originDataList" :key="item.compress_version"  :label="item.compress_version" :value="item">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="压缩版本" prop="compress_version">
          <el-input v-model="form.compress_version" auto-complete="off" size="small" placeholder="请输入压缩版本号"></el-input>
        </el-form-item>
      </div>
      <!-- 蒸馏 -->
      <div class="create-version-content" v-if="form.strategy === 'distilling'">
        <p class="content-title">压缩参数设定</p>
        <el-form-item label="待蒸馏模型" prop="compress_parameter.weights" key="distilling.weights">
          <el-input v-model="form.compress_parameter.weights" auto-complete="off" size="small" placeholder="请输入待蒸馏模型"></el-input>
        </el-form-item>
        <el-form-item label="数据集" class="form-group-dataset" prop="dataset_name" key="distilling.dataset_name">
          <el-form-item class="long_select">
            <el-select size="small" filterable v-model="form.dataset_name" @change="selectDataset"  placeholder="请选择数据集">
              <el-option
                v-for="(item) in datasetsList"
                :key="item.name"
                :label="item.name"
                :value="item.name">
              </el-option>
            </el-select>
          </el-form-item>
          <!-- 版本选择 -->
          <el-form-item class="short_select" prop="compress_parameter.dataset_id" key="distilling.dataset_id">
            <el-select
              size="small"
              filterable
              v-model="form.compress_parameter.dataset_id"
              placeholder="请选择版本">
              <el-option
                v-for="(item) in datasetsVersionList"
                :key="item.id"
                :label="item.name"
                :value="item.id">
              </el-option>
            </el-select>
          </el-form-item>
        </el-form-item>
        <el-form-item label="模型配置文件" prop="compress_parameter.cfg" key="distilling.cfg">
          <el-select v-model="form.compress_parameter.cfg" placeholder="请选择模型配置文件" size="small">
            <el-option v-for="(item) in modelConfigList" :key="item.config_value" :label="item.config_value" :value="item.config_value"></el-option>
          </el-select>
        </el-form-item>
        <!-- 选择某个模型仓库的某个版本，给到这个模型版本的id -->
        <!-- <el-form-item label="教师模型" prop="compress_parameter.t_weights" key="distilling.t_weights">
          <el-input v-model="form.compress_parameter.t_weights" auto-complete="off" size="small" placeholder="请输入教师模型"></el-input>
        </el-form-item> -->
        <!-- <el-form-item label="教师模型" class="form-group-dataset form-group-t-weights" prop="model_repo_id" key="distilling.model_repo_id">
          <el-form-item class="long_select">
            <checkTableData listType="" :config="config" ref="checkTableData" @change="(v) => getValue(v,'model_repo_id')" />
          </el-form-item>
          <el-form-item class="short_select" prop="compress_parameter.t_weights" key="distilling.t_weights">
            <checkTableData listType="" :config="configVersion" ref="checkTableData1" @change="(v) => getValue(v,'t_weights')" />
          </el-form-item>
        </el-form-item> -->
        <el-form-item label="蒸馏温度" prop="compress_parameter.temperature" key="distilling.temperature">
          <el-input v-model="form.compress_parameter.temperature" auto-complete="off" size="small" placeholder="请输入蒸馏温度"></el-input>
        </el-form-item>
        <el-form-item label="epoch" prop="compress_parameter.epochs" key="distilling.epochs">
          <el-input v-model="form.compress_parameter.epochs" auto-complete="off" size="small" placeholder="请输入epoch"></el-input>
        </el-form-item>
      </div>
      <!-- 量化 -->
      <div class="create-version-content" v-if="form.strategy === 'quantization'">
        <p class="content-title">压缩参数设定</p>
        <!-- <el-form-item label="压缩模式" prop="compress_parameter.quantitative_model"  key="quantitative_model">
          <el-radio-group v-model="form.compress_parameter.quantitative_model">
            <el-radio :label="8">8位</el-radio>
            <el-radio :label="16">16位</el-radio>
          </el-radio-group>
        </el-form-item> -->
        <el-form-item label="待量化模型" prop="compress_parameter.weights" key="quantization.weights">
          <el-input v-model="form.compress_parameter.weights" auto-complete="off" size="small" placeholder="请输入待量化模型"></el-input>
        </el-form-item>
        <!-- <el-form-item label="输出文件名" prop="compress_parameter.output_file" key="quantization.output_file">
          <el-input v-model="form.compress_parameter.output_file" auto-complete="off" size="small" placeholder="请输入输出文件名"></el-input>
        </el-form-item> -->
        <!-- <el-form-item label="epoch" prop="compress_parameter.epochs" key="quantization.epochs">
          <el-input v-model="form.compress_parameter.epochs" auto-complete="off" size="small" placeholder="请输入epoch"></el-input>
        </el-form-item> -->
      </div>
      <!-- 剪枝-稀疏化 -->
      <div class="create-version-content" v-if="form.strategy === 'pruning' && form.compress_parameter.mode === 'Sparse'">
        <div class="content-title title-button">
          <p>压缩参数设定</p>
          <!-- <el-button size="small" @click="changeMode('Prune')">>&nbsp;&nbsp;&nbsp;切换至剪枝</el-button> -->
        </div>
        <el-form-item label="操作模式" prop="desc">
          <p>稀疏化操作</p>
        </el-form-item>
        <el-form-item label="待稀疏模型" prop="compress_parameter.weights" key="Sparse.weights">
          <el-input v-model="form.compress_parameter.weights" auto-complete="off" size="small" placeholder="请输入待稀疏模型"></el-input>
        </el-form-item>
        <el-form-item label="数据集" class="form-group-dataset" prop="dataset_name" key="Sparse.dataset_name">
          <el-form-item class="long_select">
            <el-select size="small" filterable v-model="form.dataset_name" @change="selectDataset"  placeholder="请选择数据集">
              <el-option
                v-for="(item) in datasetsList"
                :key="item.name"
                :label="item.name"
                :value="item.name">
              </el-option>
            </el-select>
          </el-form-item>
          <!-- 版本选择 -->
          <el-form-item class="short_select" prop="compress_parameter.dataset_id" key="Sparse.dataset_id">
            <el-select
              size="small"
              filterable
              v-model="form.compress_parameter.dataset_id"
              placeholder="请选择版本">
              <el-option
                v-for="(item) in datasetsVersionList"
                :key="item.id"
                :label="item.name"
                :value="item.id">
              </el-option>
            </el-select>
          </el-form-item>
        </el-form-item>
        <el-form-item label="模型配置文件" prop="compress_parameter.cfg" key="Sparse.cfg">
          <el-select v-model="form.compress_parameter.cfg" placeholder="请选择模型配置文件" size="small">
            <el-option v-for="(item) in modelConfigList" :key="item.config_value" :label="item.config_value" :value="item.config_value"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="稀疏度" prop="compress_parameter.sr" key="Sparse.compress_parameter.sr">
          <el-input-number v-model="form.compress_parameter.sr" placeholder="请输入稀疏度" :precision='5' :min="0.00001" :max="0.99999" size="small" controls-position="right"></el-input-number><span class="memo">参考范围：0.00001~0.99999</span>
        </el-form-item>
        <el-form-item label="优化器" prop="compress_parameter.optimizer" key="Sparse.compress_parameter.optimizer">
          <el-select v-model="form.compress_parameter.optimizer" placeholder="请选择优化器" size="small">
            <el-option v-for="(item) in optimizerList" :key="item.name" :label="item.name" :value="item.type">
            </el-option>
          </el-select>
        </el-form-item>
        <!-- <el-form-item label="输出文件名" prop="compress_parameter.output_file" key="Sparse.compress_parameter.output_file">
          <el-input v-model="form.compress_parameter.output_file" auto-complete="off" size="small" placeholder="请输入输出文件名"></el-input>
        </el-form-item> -->
        <el-form-item label="epoch" prop="compress_parameter.epochs" key="Sparse.compress_parameter.epochs">
          <el-input v-model="form.compress_parameter.epochs" auto-complete="off" size="small" placeholder="请输入epoch"></el-input>
        </el-form-item>
      </div>
      <!-- 剪枝-剪枝 -->
      <div class="create-version-content" v-if="form.strategy === 'pruning' && form.compress_parameter.mode === 'Prune'">
        <div class="content-title title-button">
          <p>压缩参数设定</p>
          <!-- <el-button size="small" @click="changeMode('FineTuning')">>&nbsp;&nbsp;&nbsp;切换至微调</el-button> -->
        </div>
        <el-form-item label="操作模式" prop="desc">
          <p>剪枝操作</p>
        </el-form-item>
        <el-form-item label="待剪枝模型" prop="compress_parameter.weights" key="Prune.compress_parameter.weights">
          <el-input v-model="form.compress_parameter.weights" auto-complete="off" size="small" placeholder="请输入待剪枝模型"></el-input>
        </el-form-item>
        <el-form-item label="数据集" class="form-group-dataset" prop="dataset_name"  key="Prune.compress_parameter.dataset_name">
          <el-form-item class="long_select">
            <el-select size="small" filterable v-model="form.dataset_name" @change="selectDataset"  placeholder="请选择数据集">
              <el-option
                v-for="(item) in datasetsList"
                :key="item.name"
                :label="item.name"
                :value="item.name">
              </el-option>
            </el-select>
          </el-form-item>
          <!-- 版本选择 -->
          <el-form-item class="short_select" prop="compress_parameter.dataset_id"  key="Prune.compress_parameter.dataset_id">
            <el-select
              size="small"
              filterable
              v-model="form.compress_parameter.dataset_id"
              placeholder="请选择版本">
              <el-option
                v-for="(item) in datasetsVersionList"
                :key="item.id"
                :label="item.name"
                :value="item.id">
              </el-option>
            </el-select>
          </el-form-item>
        </el-form-item>
        <el-form-item label="模型配置文件" prop="compress_parameter.cfg" key="Prune.compress_parameter.cfg">
          <el-select v-model="form.compress_parameter.cfg" placeholder="请选择模型配置文件" size="small">
            <el-option v-for="(item) in modelConfigList" :key="item.config_value" :label="item.config_value" :value="item.config_value"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="剪枝比例" prop="compress_parameter.percent" key="Prune.compress_parameter.percent">
          <el-input-number v-model="form.compress_parameter.percent" placeholder="请输入剪枝比例" :precision='2' :min="0.01" :max="0.99" size="small" controls-position="right"></el-input-number><span class="memo">参考范围：0.01~0.99</span>
        </el-form-item>
        <el-form-item label="优化器" prop="compress_parameter.optimizer" key="Prune.compress_parameter.optimizer">
          <el-select v-model="form.compress_parameter.optimizer" placeholder="请选择优化器" size="small">
            <el-option v-for="(item) in optimizerList" :key="item.name" :label="item.name" :value="item.type">
            </el-option>
          </el-select>
        </el-form-item>
        <!-- <el-form-item label="输出文件名" prop="compress_parameter.output_file" key="Prune.compress_parameter.output_file">
          <el-input v-model="form.compress_parameter.output_file" auto-complete="off" size="small" placeholder="请输入输出文件名"></el-input>
        </el-form-item> -->
        <!-- <el-form-item label="epoch" prop="compress_parameter.epochs" key="Prune.compress_parameter.epochs">
          <el-input v-model="form.compress_parameter.epochs" auto-complete="off" size="small" placeholder="请输入epoch"></el-input>
        </el-form-item> -->
      </div>
      <!-- 剪枝-微调 -->
      <div class="create-version-content" v-if="form.strategy === 'pruning' && form.compress_parameter.mode === 'FineTuning'">
        <div class="content-title">压缩参数设定</div>
        <el-form-item label="操作模式" prop="desc">
          <p>微调操作</p>
        </el-form-item>
        <el-form-item label="待微调模型" prop="compress_parameter.weights" key="FineTuning.compress_parameter.weights">
          <el-input v-model="form.compress_parameter.weights" auto-complete="off" size="small" placeholder="请输入待微调模型"></el-input>
        </el-form-item>
        <el-form-item label="数据集" class="form-group-dataset" prop="dataset_name" key="FineTuning.compress_parameter.dataset_name">
          <el-form-item class="long_select">
            <el-select size="small" filterable v-model="form.dataset_name" @change="selectDataset"  placeholder="请选择数据集">
              <el-option
                v-for="(item) in datasetsList"
                :key="item.name"
                :label="item.name"
                :value="item.name">
              </el-option>
            </el-select>
          </el-form-item>
          <!-- 版本选择 -->
          <el-form-item class="short_select" prop="compress_parameter.dataset_id" key="FineTuning.compress_parameter.dataset_id">
            <el-select
              size="small"
              filterable
              v-model="form.compress_parameter.dataset_id"
              placeholder="请选择版本">
              <el-option
                v-for="(item) in datasetsVersionList"
                :key="item.id"
                :label="item.name"
                :value="item.id">
              </el-option>
            </el-select>
          </el-form-item>
        </el-form-item>
        <el-form-item label="优化器" prop="compress_parameter.optimizer" key="FineTuning.compress_parameter.optimizer">
          <el-select v-model="form.compress_parameter.optimizer" placeholder="请选择优化器" size="small">
            <el-option v-for="(item) in optimizerList" :key="item.name" :label="item.name" :value="item.type">
            </el-option>
          </el-select>
        </el-form-item>
        <!-- <el-form-item label="输出文件名" prop="compress_parameter.output_file" key="FineTuning.compress_parameter.output_file">
          <el-input v-model="form.compress_parameter.output_file" auto-complete="off" size="small" placeholder="请输入输出文件名"></el-input>
        </el-form-item> -->
        <el-form-item label="epoch" prop="compress_parameter.epochs" key="FineTuning.compress_parameter.epochs">
          <el-input v-model="form.compress_parameter.epochs" auto-complete="off" size="small" placeholder="请输入epoch"></el-input>
        </el-form-item>
      </div>
    </el-form>
    <div class="operate-btn" v-if="form.strategy">
      <el-button type="primary" size="small" @click="submitCreate" :loading="submitLaoding">执行</el-button>
      <el-button @click="cancel" size="small">取消</el-button>
    </div>
    <!-- workbench dialogs -->
    <create-workbench ref="workbenchDialog" @create="createSetting"></create-workbench>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import ModelCompression from '@/services/model-compression.service'; // eslint-disable-line
import ProjectService from '@/services/project.service'; // eslint-disable-line
import CreateWorkbench from '../../dialogs/create-workbench.vue';
// import checkTableData from '../../dialogs/check-table-data.vue';
// import { annotationTypeFilter } from '../../../filters/commen.filter';
// import date from '../../../../tools/date';

export default {
  components: { CreateWorkbench },
  data() {
    const checkWeights = (rule, value, callback) => { // eslint-disable-line
      if (!value) {
        if (this.form.strategy === 'distilling') {
          return callback(new Error('请输入待蒸馏模型'));
        } if (this.form.strategy === 'quantization') {
          return callback(new Error('请输入待量化模型'));
        } if (this.form.strategy === 'pruning') {
          switch (this.form.compress_parameter.mode) {
            case 'Sparse':
              return callback(new Error('请输入待稀疏化模型'));
            case 'Prune':
              return callback(new Error('请输入待剪枝模型'));
            case 'FineTuning':
              return callback(new Error('请输入待微调模型'));
            default: return callback();
          }
        }
      }
      return callback();
    };
    const checkTemperature = (rule, value, callback) => { // eslint-disable-line
      if (!value) {
        return callback(new Error('请输入蒸馏温度'));
      } if (!/^[1-9]\d*$/.test(value)) {
        return callback(new Error('蒸馏温度只能为数字'));
      } if (Number(value) < 4 || Number(value) > 20) {
        return callback(new Error('蒸馏温度请控制在4-20度间'));
      }
      callback();
    };
    return {
      form: {
        strategy: '',
        compress_version: '',
        parentItem: {
          compress_parameter: {
            mode: 'Sparse' // Sparse稀疏化Prune剪枝FineTuning微调
          }
        },
        // model_repo_id: '',
        parent_version_id: '',
        parent_version: '',
        dataset_name: '',
        compress_parameter: {
          weights: '',
          epochs: '',
          // output_file: '',
          // t_weights: '',
          temperature: '',
          cfg: '',
          sr: 0.00001,
          percent: '',
          dataset_id: '',
          optimizer: '',
          mode: 'Sparse' // Sparse稀疏化Prune剪枝FineTuning微调
        }
      },
      strategyList: [
        { name: '蒸馏', label: 'distilling' },
        { name: '剪枝', label: 'pruning' },
        { name: '量化', label: 'quantization' }
      ],
      optimizerList: [{ type: 'adam', name: 'adam' }],
      rules: {
        strategy: [{ required: true, message: '请选择压缩策略', trigger: 'change' }],
        compress_version: [{ required: true, message: '请输入压缩版本', trigger: 'blur' }],
        parentItem: [{ required: true, message: '请选择待压缩版本', trigger: 'change' }],
        'compress_parameter.dataset_id': [{ required: true, message: '请选择数据集版本', trigger: 'change' }],
        dataset_name: [{ required: true, message: '请选择数据集', trigger: 'change' }],
        'compress_parameter.cfg': [{ required: true, message: '请选择模型配置文件', trigger: 'blur' }],
        'compress_parameter.sr': [{ required: true, message: '请输入稀疏度', trigger: 'blur' }],
        'compress_parameter.percent': [{ required: true, message: '请输入剪枝比例', trigger: 'blur' }],
        'compress_parameter.weights': [{ required: true, validator: checkWeights, trigger: 'blur' }],
        // model_repo_id: [{ required: true, message: '请选择模型', trigger: 'change' }],
        // 'compress_parameter.t_weights': [{ required: true, message: '请输入教师模型', trigger: 'blur' }],
        'compress_parameter.temperature': [{ required: true, validator: checkTemperature, trigger: 'blur' }],
        'compress_parameter.epochs': [{ required: true, message: '请输入epoch', trigger: 'blur' }, { pattern: /^[1-9]\d*$/, message: 'epoch只能为整数' }],
        'compress_parameter.optimizer': [{ required: true, message: '请选择优化器', trigger: 'change' }],
      },
      submitLaoding: false, // 提交loading
      modelCompressId: '',
      originDataList: [], // 待压缩版本
      datasetsList: [], // 数据集列表
      datasetsVersionList: [], // 数据版本列表
      modelConfigList: [], // 模型配置文件
    };
  },
  computed: {
    ...get('space/*'),
    // config() {
    //   const column = [{
    //     prop: 'model_name',
    //     label: '模型名称'
    //   }, {
    //     prop: 'model_type',
    //     label: '模型类型',
    //     formatter: (r, i, v) => annotationTypeFilter(v)
    //   }, {
    //     prop: 'version_count',
    //     label: '版本个数'
    //   }, {
    //     prop: 'desc',
    //     label: '简介'
    //   }, {
    //     prop: 'created_at',
    //     label: '创建时间',
    //     sortable: true,
    //     formatter: (r, i, v) => date.unixDate(v)
    //   }, {
    //     prop: 'username',
    //     label: '创建人'
    //   }];
    //   return {
    //     column, api: 'getModelV2', placeholder: '搜索模型名称', label: 'model_name'
    //   };
    // },
    // configVersion() {
    //   const column = [{
    //     prop: 'model_version',
    //     label: '版本号'
    //   }, {
    //     prop: 'ai_framework_type',
    //     label: 'AI框架',
    //   }, {
    //     prop: 'model_net',
    //     label: '模型网络'
    //   }, {
    //     prop: 'model_file_type',
    //     label: '模型文件格式',
    //     formatter: (r, i, v) => (v === 'origin' ? 'pytorch' : 'torchscript')
    //   }, {
    //     prop: 'model_accuracy',
    //     label: '准确度',
    //   }, {
    //     prop: 'model_precision',
    //     label: '精确度'
    //   }, {
    //     prop: 'desc',
    //     label: '描述',
    //   }];
    //   return {
    //     column, api: 'getModelVersionV2', placeholder: '搜索模型版本', params: this.form.model_repo_id, label: 'model_version'
    //   };
    // },
  },
  created() {
    this.modelCompressId = this.$route.params.id;
    this.getModelVersionList(); // 待压缩版本
    this.getDatasetlist(); // 数据集列表
    this.getModelConfig(); // 获取模型配置文件
  },
  methods: {
    // 获取所有压缩版本列表-成功
    getModelVersionList() {
      ModelCompression.getAllVersionList(this.space.id, this.modelCompressId).then((res) => {
        this.originDataList = res.data || [];
      });
    },
    // 改变压缩策略
    changeStrategy() {
      if (this.form.parent_version_id) {
        this.form.parentItem = {
          compress_parameter: {
            mode: 'Sparse' // Sparse稀疏化Prune剪枝FineTuning微调
          }
        };
        this.form.parent_version_id = "";
        this.form.parent_version = "";
      }
    },
    // 选择待压缩版本
    changeOriginVersion(item) {
      // 清空操作 重置压缩策略
      if (item === '') {
        this.strategyList = [{ name: '蒸馏', label: 'distilling' }, { name: '剪枝', label: 'pruning' }, { name: '量化', label: 'quantization' }];
        return;
      }
      this.form.parent_version_id = item.id;
      this.form.parent_version = item.compress_version;
      /**
        * 蒸馏，剪枝，量化，做了剪枝、量化不能做蒸馏，蒸馏后可以剪枝,做了量化不能做剪枝, 剪枝、蒸馏可以量化
        * 稀疏化之后只能剪枝，剪枝完只能微调
        * 稀疏化-剪枝-微调 每个节点都不能重复 Sparse-Prune-FineTuning
      */
      if (item.strategy === 'quantization') { // 量化
        // 做了量化后不能再进行其他操作
        this.strategyList = [{ name: '蒸馏', label: 'distilling' }, { name: '剪枝', label: 'pruning' }, { name: '量化', label: 'quantization' }];
        this.form.strategy = '';
        this.$message({
          type: 'error',
          message: '量化过的版本不允许再进行操作，请选择其他待压缩版本！'
        });
      } else if (item.strategy === 'pruning') { // 剪枝
        this.strategyList = [
          { name: '剪枝', label: 'pruning' },
          { name: '量化', label: 'quantization' }
        ];
        switch (item.compress_parameter.mode) {
          case 'Sparse':
            this.form.compress_parameter.mode = 'Prune';
            break;
          case 'Prune':
            this.form.compress_parameter.mode = 'FineTuning';
            break;
          case 'FineTuning':
            // 微调操作后，不能再继续微调，只能进行量化
            this.form.compress_parameter.mode = '';
            this.strategyList = [{ name: '量化', label: 'quantization' }];
            break;
          default: '';
        }
      } else if (item.strategy === 'distilling') { // 蒸馏的
        this.strategyList = [
          { name: '剪枝', label: 'pruning' },
          { name: '量化', label: 'quantization' }
        ];
        // 蒸馏的做稀疏化
        this.form.compress_parameter.mode = 'Sparse';
      } else if (item.strategy === '') { // 只有这种的可以蒸馏
        this.strategyList = [{ name: '蒸馏', label: 'distilling' }, { name: '剪枝', label: 'pruning' }, { name: '量化', label: 'quantization' }];
        if (this.form.strategy === 'pruning') {
          this.form.compress_parameter.mode = 'Sparse';
        }
      }
    },
    // 获取数据集列表
    getDatasetlist() {
      ProjectService.getDatasetlist(this.space.id).then((res) => {
        this.datasetsList = res.data;
      });
    },
    // 数据选择
    selectDataset(val) {
      this.form.compress_parameter.dataset_id = '';
      this.datasetsVersionList = [];
      this.getDatasetVersionlist(val);
    },
    // 获取数据集版本列表
    getDatasetVersionlist(name) {
      ProjectService.getDatasetVersionlist(this.space.id, { name }).then((res) => {
        this.datasetsVersionList = res.data;
      });
    },
    // 获取模型配置文件
    getModelConfig() {
      ModelCompression.getModelConfig().then((res) => {
        this.modelConfigList = res || [];
      });
    },
    // 切换至剪枝
    changeMode(mode = 'Sparse') {
      const modelist = {
        Prune: '剪枝',
        FineTuning: '微调'
      };
      this.$confirm(`将切换为${modelist[mode]}模式，该操作不可逆，是否继续操作？`, `是否确认切换到${modelist[mode]}`, {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        this.form.compress_parameter.mode = mode;
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消切换'
        });
      });
    },
    // 创建模型版本
    submitCreate() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        console.log('form', this.form);
        this.$refs.workbenchDialog.show();

      });
    },
    // 配置工作台
    createSetting(info) {
      const formData = JSON.parse(JSON.stringify(this.form));
      formData.container_resource_json = info;
      // console.log('formData', formData);
      formData.compress_parameter.percent = String(formData.compress_parameter.percent);
      formData.compress_parameter.sr = String(formData.compress_parameter.sr);
      // 删除无用字段
      delete formData.parentItem;
      delete formData.dataset_name;
      const compress_parameter = ['cfg', 'dataset_id', 'epochs', 'mode', 'optimizer', 'percent', 'sr', 'weights', 't_weights', 'temperature'];
      compress_parameter.forEach((item) => {
        if (!formData.compress_parameter[item]) {
          delete formData.compress_parameter[item];
        }
      });
      this.submitLaoding = true;
      ModelCompression.createModelVersion(this.space.id, this.modelCompressId, formData).then(() => {
        this.$message({
          showClose: true,
          message: '压缩任务执行成功！',
          type: 'success'
        });
        this.$router.go(-1);
      }).finally(() => {
        this.submitLaoding = false;
      });
    },
    // 取消创建
    cancel() {
      this.$router.go(-1);
    },
    // getValue(v, name) {
    //   if (name === 't_weights') {
    //     this.$refs.form.clearValidate('compress_parameter.t_weights');
    //     this.form.compress_parameter.t_weights = v.id;
    //   } else {
    //     this.$refs.checkTableData1.clear();
    //     this.$refs.form.clearValidate('model_repo_id');
    //     this.form[name] = v.id;
    //   }
    // },
  }
};
</script>
<style lang="scss" scoped>
.create-compression-task{
  padding: 20px 20px 0;
  .create-version-content {
    background-color: #fff;
    margin-bottom: 20px;
    padding: 20px;
    .content-title {
      font-size: 16px;
      font-weight: 500;
      margin-bottom: 22px;
    }
    .upload-font {
      margin-left: 5px;
      font-size: 12px;
    }
    .el-upload__tip {
      height: 14px;
      line-height: 14px;
    }
    .operate-btn {
      margin-top: 30px;
    }
    .el-upload__down {
      font-size: 14px;
      margin-left: 4px;
      color: #1890FF;
      cursor: pointer;
    }
    .upload-image .el-button--small {
      padding: 6px 15px;
    }
    .uplaod-item-btn {
      height: 30px;
      margin-top: 4px;
      margin-right: 10px;
    }
    .uplaod-item-align {
      display: flex;
    }
    .upload-get-error {
      font-size: 12px;
      margin-right: 14px;
      color: #F5222D;
    }
  }
  .label-align {
    display: flex;
    align-items: center;
    .icon-up {
      margin-left:  3px;
      margin-top: -1px;
    }
  }
  .memo {
    margin-left: 10px;
    color: rgba(0, 0, 0, 0.45);
  }
  .title-button {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  /deep/ .form-item-align  .el-form-item__label {
    display: flex;
    align-items: center;
  }
  /deep/ .create-version-content .el-form-item__label {
    font-size: 14px;
    height: 14px;
    line-height: 14px;
    margin-bottom: 10px;
    padding: 0;
    font-weight: 500;
    color: #000;
  }
  /deep/ .create-version-content .el-form-item {
    margin-bottom: 20px;
  }
  /deep/ .create-version-content .el-select .el-input, /deep/ .create-version-content .el-input-number, /deep/ .create-version-content .el-input, /deep/ .create-version-content  .el-textarea {
    width: 600px;
  }
  /deep/ .create-version-content .el-upload-list {
    width: 600px;
  }
  /deep/ .create-version-content .uplaod-item-align .el-upload-list {
    margin-left: -90px !important
  }
  /deep/ .form-group-dataset .el-form-item__content:nth-child(2) {
    display: flex;
  }
  /deep/ .form-group-dataset .long_select .el-input {
    width: 400px !important;
    margin-right: 10px;
  }
  /deep/ .form-group-dataset .short_select .el-input {
    width: 190px !important;
  }
  /deep/ .form-group-dataset .el-form-item__error {
    margin-left: 0;
  }
  /deep/  .form-group-t-weights .long_select button{
    width: 400px !important;
    margin-right: 10px;
  }
  /deep/ .form-group-t-weights .short_select button {
    width: 190px !important;
  }
  /deep/ .form-group-t-weights .checkTableData .current_value {
    margin-left: 0;
  }
}
</style>
