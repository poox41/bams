<!--
 * @Description: 创建版本
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-25 17:54:20
 * @LastEditors: Tentel
 * @LastEditTime: 2023-02-02 11:13:43
-->
<template>
  <div class="model-create-version">
    <div class="create-version-content">
      <p class="content-title">版本信息</p>
      <el-form :model="form" :rules="rules" label-width="100px" label-position="top" ref="form" @submit.native.prevent>
        <el-form-item label="版本号" prop="model_version">
          <el-input v-model="form.model_version" auto-complete="off" size="small" placeholder="请输入版本号"></el-input>
        </el-form-item>
        <el-form-item label="版本描述" prop="desc"  key="desc">
          <el-input v-model="form.desc" maxlength="512" type="textarea" resize="none" auto-complete="off" size="small" placeholder="请输入版本描述"></el-input>
        </el-form-item>
        <el-form-item label="模型来源" prop="model_source" key="model_source">
          <el-select v-model="form.model_source" placeholder="请选择模型来源" size="small" @change="getTrainsList">
            <el-option v-for="(item) in modelOrigin" :key="item.name" :label="item.name" :value="item.type">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item v-if="form.model_source === 'training'" label="选择训练" prop="train_task_id" key="train_task_id">
          <el-select v-model="form.train_task_id" placeholder="请选择训练" size="small">
            <el-option v-for="(item) in trainsList" :key="item.id" :label="item.name" :value="item.id">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="模型分类" prop="model_type" key="model_type">
          <el-select v-model="form.model_type" placeholder="请选择模型分类" disabled size="small">
            <el-option v-for="(item, index) in modelType" :key="index" :label="item.name" :value="item.type">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="AI 框架" prop="ai_framework_name" key="ai_framework_name">
          <el-select v-model="form.ai_framework_name" value-key="id" placeholder="请选择AI 框架" size="small" @change="changeAiType">
            <el-option v-for="(item) in modelAi" :key="item.id" :label="item.name" :value="item">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="模型网络" prop="model_net" key="model_net">
          <el-select v-model="form.model_net" filterable placeholder="请选择模型网路" size="small">
            <el-option v-for="(item) in modelNetwork" :key="item" :label="item" :value="item">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="模型文件格式" prop="model_file_type" key="model_file_type">
          <el-radio-group v-model="form.model_file_type" v-if="form.ai_framework_type === 'tensorflow'">
            <el-radio label="savedmodel">savedmodel格式</el-radio>
          </el-radio-group>
          <el-radio-group v-model="form.model_file_type" v-else>
            <el-radio label="origin" >pytorch格式</el-radio>
            <el-radio label="torchscript" > torchscript格式</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item prop="model_upload_rule"  class="form-item-align" key="model_upload_id">
          <div slot="label" class="label-align">
            <div>模型文件</div>
            <el-tooltip placement="top">
              <div slot="content">
                {{form.ai_framework_type ==='tensorflow' ? "只支持SavedModel" : 'pytorch 原始模型和 torchscript'}}
              </div>
              <i class="newiconfont icon-Info icon-up"></i>
            </el-tooltip>
          </div>
          <div :class="[form.model_source === 'training' ? 'uplaod-item-align' : '']">
            <el-button v-if="form.model_source === 'training'" :disabled="model_upload_status" size="small" class="uplaod-item-btn" @click="getUploadPath('model')">自动获取</el-button>
            <el-upload
              ref="modelUpload"
              :class="form.model_upload_rule !== '' ? 'upload-demo upload-image upload-image-align' : 'upload-demo upload-image '"
              action="#"
              :disabled="form.ai_framework_type === ''"
              :limit="1"
              :http-request="(file) => beforeUpload(file, 'model')"
              :file-list="model_file_list"
              :on-remove="(file, fileList) => removeFile(file, fileList,'model')"
              >
              <el-button size="small" :loading="model_loading" :disabled="form.model_upload_rule !== '' || form.ai_framework_type === ''"><i class="newiconfont icon-Upload upload-icon"><span class="upload-font">{{model_progress ? `上 传 （${model_progress}%）` : '上 传'}}</span></i></el-button>
            </el-upload>
          </div>
          <div class="el-upload__tip" v-if="model_upload_status"><span class="upload-get-error">{{model_upload_errormsg}}</span></div>
        </el-form-item>
        <!-- <el-form-item prop="net_upload_rule" class="form-item-align" key="net_upload_id" v-if="form.ai_framework_type !=='tensorflow'">
          <div slot="label" class="label-align">
            <div>网络文件</div>
            <el-tooltip placement="top">
              <div slot="content">
                完整的网络定义文件，定义了 Model 类并继承于 torch.nn.module
              </div>
              <i class="newiconfont icon-Info icon-up"></i>
            </el-tooltip>
          </div>
          <div :class="[form.model_source === 'training' ? 'uplaod-item-align' : '']">
            <el-button v-if="form.model_source === 'training'" :disabled="net_upload_status" size="small" class="uplaod-item-btn" @click="getUploadPath('net')">自动获取</el-button>
            <el-upload
              ref="netUpload"
              class="upload-demo upload-image"
              action="#"
              :limit="1"
              :http-request="(file) => beforeUpload(file, 'net')"
              :file-list="net_file_list"
              :on-remove="(file, fileList) => removeFile(file, fileList,'net')"
              >
              <el-button size="small" :loading="net_loading" :disabled="form.net_upload_rule !== ''" ><i class="newiconfont icon-Upload upload-icon"><span class="upload-font">上 传</span></i></el-button>
            </el-upload>
          </div>
          <div class="el-upload__tip" v-if="net_upload_status" ><span class="upload-get-error">{{net_upload_errormsg}}</span></div>
        </el-form-item> -->
        <el-form-item prop="tag_upload_rule"  class="form-item-align" key="tag_upload_id">
          <div slot="label" class="label-align">
            <div>标签文件</div>
            <el-tooltip placement="top">
              <div slot="content">
                txt 文件按行分隔标签，并且标签顺序和训练保持一致
              </div>
              <i class="newiconfont icon-Info icon-up"></i>
            </el-tooltip>
            <div class="el-upload__down" @click="downLoadSetting('/v1/blobs/static/modelrepo/tag-template.txt')">下载模板文件</div>
          </div>
          <div :class="[form.model_source === 'training' ? 'uplaod-item-align' : '']">
            <el-button v-if="form.model_source === 'training'" :disabled="tag_upload_status"  size="small" class="uplaod-item-btn" @click="getUploadPath('tag')">自动获取</el-button>
            <el-upload
              ref="tagUpload"
              :class="form.tag_upload_rule !== '' ? 'upload-demo upload-image upload-image-align' : 'upload-demo upload-image '"
              action="#"
              :limit="1"
              :http-request="(file) => beforeUpload(file, 'tag')"
              :file-list="tag_file_list"
              :on-remove="(file, fileList) => removeFile(file, fileList,'tag')"
              >
              <el-button size="small" :loading="tag_loading" :disabled="form.tag_upload_rule !== ''" ><i class="newiconfont icon-Upload upload-icon"><span class="upload-font">{{tag_progress ? `上 传 （${tag_progress}%）` : '上 传'}}</span></i></el-button>
            </el-upload>
          </div>
          <div class="el-upload__tip" v-if="tag_upload_status"><span  class="upload-get-error">{{tag_upload_errormsg}}</span></div>
        </el-form-item>
        <el-form-item prop="setting_upload_rule"  class="form-item-align" key="setting_upload_id">
          <div slot="label" class="label-align">
            <div>模型配置</div>
            <el-tooltip placement="top">
              <div slot="content">
                包括图片的大小配置
              </div>
              <i class="newiconfont icon-Info icon-up"></i>
            </el-tooltip>
            <div class="el-upload__down" @click="downLoadSetting('/v1/blobs/static/modelrepo/setting-template.json')">下载模板文件</div>
          </div>
          <div >
            <!-- <el-button v-if="form.model_source === 'training'" :disabled="setting_upload_status" size="small" class="uplaod-item-btn" @click="getUploadPath('setting')">自动获取</el-button> -->
            <el-upload
              ref="settingUpload"
              :class="form.setting_upload_rule !== '' ? 'upload-demo upload-image upload-image-align' : 'upload-demo upload-image '"
              action="#"
              :limit="1"
              :http-request="(file) => beforeUpload(file, 'setting')"
              :file-list="setting_file_list"
              :on-remove="(file, fileList) => removeFile(file, fileList,'setting')"
              >
              <el-button size="small" :loading="setting_loading" :disabled="form.setting_upload_rule !== ''" ><i class="newiconfont icon-Upload upload-icon"><span class="upload-font">{{setting_progress ? `上 传 （${setting_progress}%）` : '上 传'}}</span></i></el-button>
            </el-upload>
          </div>
          <!-- <div class="el-upload__tip"></div> -->
        </el-form-item>
      </el-form>
      <div class="operate-btn">
        <el-button v-permission:ModelRepoList="'modelRepo.manage'" type="primary" size="small" @click="submitCreate" :loading="submitLaoding">确认</el-button>
        <el-button @click="cancel" size="small">取消</el-button>
      </div>
    </div>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import { cloneDeep } from 'lodash';
import axios from 'axios';
import StorageService from '@/services/storage.service';
import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line
import tools from '@/tools';
import Cookies from 'js-cookie';

export default {
  data() {
    return {
      repoId: '', // 仓库id
      form: {
        model_version: '',
        model_source: '',
        model_net: '',
        model_type: '',
        ai_framework_type: '',
        ai_framework_id: '',
        model_file_type: '',
        model_upload_id: '',
        tag_upload_id: '',
        // net_upload_id: '',
        setting_upload_id: '',
        model_upload_path: '',
        tag_upload_path: '',
        // net_upload_path: '',
        setting_upload_path: '',
        desc: '',
        train_task_id: '',
        // 仅为校验使用
        model_upload_rule: '',
        tag_upload_rule: '',
        // net_upload_rule: '',
        setting_upload_rule: '',
      },
      aiFrameworkSelect: '', // ai框架选择
      rules: {
        model_version: [{ required: true, message: '请输入版本号', trigger: 'blur' }],
        model_source: [{ required: true, message: '请选择模型来源', trigger: 'change' }],
        model_type: [{ required: true, message: '请选择模型分类', trigger: 'change' }],
        ai_framework_name: [{ required: true, message: '请选择AI 框架', trigger: 'change' }],
        model_net: [{ required: true, message: '请选择模型网络', trigger: 'change' }],
        model_file_type: [{ required: true, message: '请选择模型文件格式', trigger: 'change' }],
        train_task_id: [{ required: true, message: '请选择训练', trigger: 'change' }],
        model_upload_rule: [{ required: true, message: '请上传模型文件', trigger: 'change' }],
        // net_upload_rule: [{ required: true, message: '请上传网络文件', trigger: 'change' }],
        tag_upload_rule: [{ required: true, message: '请上传标签文件', trigger: 'change' }],
        setting_upload_rule: [{ required: true, message: '请上传模型配置', trigger: 'change' }],
      },
      modelNetList: [], // 模型网络类型
      modelOrigin: [ // 模型来源
        { name: '本地上传', type: 'local' },
        { name: '训练任务导入', type: 'training' }
      ],
      modelType: [ // 模型分类
        { name: '图片检测', type: 'img_detect' },
        { name: '图片分类', type: 'img_classification' },
        { name: '文本检测', type: 'text_detect' },
        { name: '文本分类', type: 'text_classification' },
      ],
      trainsList: [], // 训练任务列表
      submitLaoding: false, // 提交loading
      modelAi: [], // ai 框架
      modelNetwork: [], // 模型网络
      model_upload_id: '', // 模型文件上传id
      model_upload_path: '',
      model_upload_status: false, // 自动获取状态-是否成功
      model_upload_errormsg: '', // 错误提示
      model_loading: false, // 上传状态
      model_file_list: [],
      model_progress: 0, // 上传进度
      tag_upload_id: '', // 标签文件
      tag_upload_path: '',
      tag_file_list: [],
      tag_upload_status: false, // 自动获取状态-是否成功
      tag_upload_errormsg: '', // 错误提示
      tag_loading: false, // 上传状态
      tag_progress: 0, // 上传进度
      // net_upload_id: '', // 网络文件
      // net_upload_path: '',
      // net_file_list: [],
      // net_upload_status: false, // 自动获取状态-是否成功
      // net_upload_errormsg: '', // 错误提示
      // net_loading: false, // 上传状态
      setting_upload_id: '', // 模型配置
      setting_upload_path: '',
      setting_file_list: [],
      setting_loading: false, // 上传状态
      setting_upload_status: false, // 自动获取状态-是否成功
      setting_progress: 0, // 上传进度
      setting_upload_errormsg: '' // 错误提示
    };
  },
  computed: {
    ...get('space/*'),
  },
  created() {
    this.repoId = this.$route.params.id;
    this.getAiList();
    this.getModelDetail();
  },
  methods: {
    // 获取模型详情
    getModelDetail() {
      ModelRepository.getModelDetail(this.space.id, this.repoId).then((res) => {
        this.form = {
          ...this.form,
          model_type: res.data.model_type
        };
        this.getModleNetList(res.data.model_type);
      });
    },
    // 获取模型网络类型
    getModleNetList(model_type) {
      ModelRepository.getModelNetList(this.space.id, { model_type }).then((res) => {
        this.modelNetList = res.data;
      });
    },
    // 获取ai框架
    getAiList() {
      ModelRepository.getAiList().then((res) => {
        this.modelAi = res.data;
      });
    },
    // 训练任务导入-获取训练任务列表
    getTrainsList(val) {
       // 文件上传初始化
      this.form = {
        ...this.form,
        model_upload_id: '',
        tag_upload_id: '',
        // net_upload_id: '',
        setting_upload_id: '',
        model_upload_path: '',
        tag_upload_path: '',
        // net_upload_path: '',
        setting_upload_path: '',
        // 仅为校验使用
        model_upload_rule: '',
        tag_upload_rule: '',
        // net_upload_rule: '',
        setting_upload_rule: ''
      };
      const fileArr = ['model', 'tag', 'setting'];
      fileArr.forEach((type) => {
        this[`${type}_upload_status`] = false;
        this.$refs[`${type}Upload`].clearFiles();
        this[`${type}_progress`] = 0;
      });
      if (val === 'training') {
        // 获取训练列表
        ModelRepository.getTrainsList(this.space.id).then((res) => {
          this.trainsList = res.data;
        });
      } else {
        this.form.train_task_id = '';
      }
    },
    // ai框架选择
    changeAiType(val) {
      this.form.ai_framework_type = val.frame_type.toLowerCase();
      this.form.ai_framework_id = val.id;
      // 模型网络
      this.modelNetwork = val.frame_type === 'TensorFlow' ? this.modelNetList.tensorflow_net : this.modelNetList.pytorch_net;
      // 初始化
      this.form.model_net = '';
      this.form.model_file_type = '';
      this.model_upload_status = false;
      this.$refs.modelUpload.clearFiles();
      this.model_progress = 0;
      this.form.model_upload_path = '';
      this.form.model_upload_rule = ''; // 仅为校验使用
    },
    // 查看默认配置
    downLoadSetting(url) {
      if (window.location.hostname === 'localhost') {
        window.open(`http://10.50.120.5:38449${url}`);
      } else {
        const localNetPath = tools.utils.getLocalNetPath();
        const originUrl = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin // eslint-disable-line
        window.open(`${originUrl}${url}`);
      }
    },
    // 训练任务-获取文件上传地址
    getUploadPath(type) {
      const { train_task_id, ai_framework_type, model_file_type } = this.form;
      if (train_task_id === '' || ai_framework_type === '' || model_file_type === '') {
        this.$message({
          showClose: true,
          message: '请先选择训练、AI框架以及模型文件格式！',
          type: 'error'
        });
        return;
      }
      const params = {
        train_task_id,
        search_type: type,
        ai_framework_type,
        model_file_type
      };
      ModelRepository.getFilePath(this.space.id, params).then((res) => {
        if (res.data.status === 'failed') {
          this[`${type}_upload_status`] = true;
          this[`${type}_upload_errormsg`] = res.data.msg;
        }
        // 赋值
        if (res.data.path) {
          this.form[`${type}_upload_path`] = res.data.path;
          this.form[`${type}_upload_rule`] = res.data.path; // 仅为校验使用
          this[`${type}_file_list`] = [{ uid: res.data.path, name: res.data.path }];
        }
      });
    },
    beforeUpload(fileItem, type) {
      const rfile = fileItem.file;
      const filetype = rfile.name.substring(rfile.name.lastIndexOf('.') + 1);
      switch (type) {
        // 文件类型判断
        case 'model':
          if (this.form.ai_framework_type === 'tensorflow') {
            if (filetype !== 'zip') {
              this.$message({
                message: '上传文件只能是 zip格式!',
                type: 'error'
              });
              this.$refs[`${type}Upload`].clearFiles();
              return;
            }

          }
          if (this.form.ai_framework_type === 'pytorch') {
            if (filetype !== 'pt') {
              this.$message({
                message: '上传文件只能是 pt格式!',
                type: 'error'
              });
              this.$refs[`${type}Upload`].clearFiles();
              return;
            }
          }
          break;
        case 'tag':
          if (filetype !== 'txt' && filetype !== 'text') {
            this.$message({
              message: '上传文件只能是 txt格式!',
              type: 'error'
            });
            this.$refs[`${type}Upload`].clearFiles();
            return;
          }
          break;
        case 'setting':
          if (filetype !== 'json') {
            this.$message({
              message: '上传文件只能是 .json格式!',
              type: 'error'
            });
            this.$refs[`${type}Upload`].clearFiles();
            return;
          }
          break;
        default:
          console.log('success');
      }
      this[`${type}_loading`] = true;
      this.uploadModleFile(rfile, type);
    },
    uploadModleFile(file, type) {
      const token = StorageService.getToken();
       // request url
      let url = '';
      if (window.location.hostname === 'localhost') {
        url = `/test/blobs/stream/upload?file_name=${file.name}`;
      } else {
        const localNetPath = tools.utils.getLocalNetPath();
        url = window.__POWERED_BY_QIANKUN__ ? `${localNetPath}/v1/blobs/stream/upload?file_name=${file.name}` : `/v1/blobs/stream/upload?file_name=${file.name}` // eslint-disable-line
      }
      // header
      const headers = {
          'Content-Type': file.type,
          Authorization: `Bearer ${token}`,
          AuthorizationSpace: this.space.id
        };
       // qiankun下增加此项
      if (window.__POWERED_BY_QIANKUN__|| Cookies.get('OAUTH_TYPE')) { // eslint-disable-line
        headers.AuthorizationType = Cookies.get('OAUTH_TYPE');
      }
      axios({
        url: url,
        method: 'post',
        data: file,
        headers,
        // 上传进度
        onUploadProgress: (progressEvent) => {
          const num = progressEvent.loaded / progressEvent.total * 100 || 0; // 百分比
          this[`${type}_progress`] = num.toFixed(2);
        }
      }).then((res) => {
        this.form[`${type}_upload_id`] = res.data.data.file_id;
        this.form[`${type}_upload_rule`] = res.data.data.file_id; // 仅为校验使用
        this[`${type}_loading`] = false;
      }).catch(() => {
        this.$refs[`${type}Upload`].clearFiles();
        this[`${type}_loading`] = false;
        this[`${type}_progress`] = 0;
      });
    },
    // 移出文件
    removeFile(file, fileList, type) {
      this.form[`${type}_upload_id`] = '';
      this.form[`${type}_upload_rule`] = ''; // 仅为校验使用
      this[`${type}_file_list`] = [];
      this[`${type}_progress`] = 0;
    },
    // 确认上传
    submitCreate() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        const formUpload = cloneDeep(this.form);
        // 删除空参数
        const fieldArr = ['model_upload_id', 'tag_upload_id', 'setting_upload_id', 'model_upload_path', 'tag_upload_path', 'setting_upload_path'];
        fieldArr.forEach((item) => {
          if (formUpload[item] === '') {
            delete formUpload[item];
          }
        });
        ['model', 'tag', 'setting'].forEach((item) => {
          delete formUpload[`${item}_upload_rule`];
        });
        this.submitLaoding = true;
        ModelRepository.createVersion(this.space.id, formUpload, this.repoId).then(() => {
          this.$message({
            showClose: true,
            message: '版本创建成功！',
            type: 'success'
          });
          this.$router.go(-1);
        }).finally(() => {
          this.submitLaoding = false;
        });
      });
    },
    // 取消创建
    cancel() {
      this.$router.go(-1);
    }
  }
};
</script>
<style lang="scss" scoped>
@import './index.scss';
</style>
