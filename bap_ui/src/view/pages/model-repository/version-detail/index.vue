<!--
 * @Description: 版本详情开发
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-22 15:09:24
 * @LastEditors: Tentel
 * @LastEditTime: 2023-02-02 11:13:46
-->
<template>
  <div class="dataset_list_box model-version">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">{{versionInfo.model_name}}</div>
      </div>
      <el-button size="small" v-permission:ModelRepoList="'modelRepo.manage'" @click="deleteVersion(versionInfo)">删除版本</el-button>
    </div>
    <section class="baseInfo">
      <h3>基本信息</h3>
      <div class="grid_content">
        <div v-for="(item,i) in formShow" :key="i" :class="{longLabel:i === 'id', 'div-align': i === 'desc'}">
          <p>{{item}}</p>
          <el-tooltip effect="dark" disabled :content="versionInfo[i] ? versionInfo[i].toString() : '-'" placement="top-start">
            <span v-if="i === 'model_source'">{{versionInfo[i] | model_source_filter}}</span>
            <span v-else-if="i === 'created_at'">{{versionInfo[i] | unix_date}}</span>
            <span v-else-if="i === 'model_file_type'">{{versionInfo[i] | model_file_type_filter}}</span>
            <div v-else-if="i === 'desc'" class="info-desc"><p class="info-content">{{versionInfo[i]}}</p></div>
            <span v-else-if="i === 'predict_status'">
              <i v-if="versionInfo[i]" class="newiconfont icon-Dot-01 icon-running icon-item" :class="{'icon-warning': versionInfo[i] === 'PENDING','icon-error': versionInfo[i] === 'FAILED','icon-stop': versionInfo[i] === 'STOP' || versionInfo[i] === 'WAITING', 'icon-success': versionInfo[i] === 'SUCCESS'}"></i>
              {{versionInfo[i] | train_status_filter}}
                <span class="operate-btn" v-permission:ModelRepoList="'modelPredict.manage'" @click="operatePredict('cancel')" v-if="versionInfo.predict_status ==='WAITING'">取消排队</span>
                <span class="operate-btn" v-permission:ModelRepoList="'modelPredict.manage'" @click="operatePredict('restart')" v-if="versionInfo.predict_status === 'STOP'">重启</span>
                <span class="operate-btn" v-permission:ModelRepoList="'modelPredict.manage'"  @click="operatePredict('stop')" v-if="versionInfo.predict_status ==='PENDING' || versionInfo.predict_status ==='RUNNING' || versionInfo.predict_status ==='CREATING'">停止</span>
                <!-- <i class="newiconfont icon-Delete icon-item"></i> -->
                <span class="operate-btn" v-permission:ModelRepoList="'modelPredict.manage'" v-if="versionInfo.predict_status === 'STOP' || versionInfo.predict_status === 'FAILED' || versionInfo.predict_status === 'SUCCESS' || versionInfo.predict_status === 'CANCEL'" @click="deletePredict">关闭推理服务</span>
              </span>
            <span v-else>{{versionInfo[i]}}</span>
          </el-tooltip>
        </div>
      </div>
    </section>
    <section>
      <el-tabs v-model="activeName" @tab-click="handleClick">
        <el-tab-pane label="模型文件" name="modelFile" class="model-file-content">
          <div class="model-file-item"><div>模型文件</div><div @click="downloadFile(true,'model_upload_url')">{{calcName('model_upload_path')}}</div></div>
          <!-- <p class="model-file-item" v-if="versionInfo.ai_framework_type === 'pytorch'"><span>网络文件</span><span @click="downloadFile('net_upload_url')">{{calcName('net_upload_path')}}</span></p> -->
          <div class="model-file-item">
            <div>标签文件</div><div @click="downloadFile(true,'tag_upload_url')">{{calcName('tag_upload_path')}}</div>
            <el-upload
              ref="tagUpload"
              class="upload-demo upload-image reuplaod"
              action="#"
              :limit="1"
              :http-request="(file) => reloadUpload(file, 'tag')"
              :file-list="tag_file_list"
              :on-remove="(file, fileList) => removeFile(file, fileList,'tag')"
              >
              <!-- <el-button class="upload-btn" size="mini" type="primary" :loading="tag_loading">
                <i class="newiconfont icon-Upload"><span class="upload-font">{{tag_progress ? `重新上传 （${tag_progress}%）` : '重新上传'}}</span></i>
              </el-button> -->
              <el-button size="mini" type="primary" :loading="tag_loading"><i class="newiconfont icon-Upload icon-reload"></i>{{tag_progress ? `重新上传 （${tag_progress}%）` : '重新上传'}}</el-button>
            </el-upload>
          </div>
          <div class="model-file-item">
            <div>模型配置</div><div @click="downloadFile(true,'setting_upload_url')">{{calcName('setting_upload_path')}}</div>
            <el-upload
              ref="settingUpload"
              action="#"
              :limit="1"
              :http-request="(file) => reloadUpload(file, 'setting')"
              :file-list="setting_file_list"
              :on-remove="(file, fileList) => removeFile(file, fileList,'setting')"
              >
              <el-button size="mini" type="primary" :loading="setting_loading"><i class="newiconfont icon-Upload icon-reload"></i>{{setting_progress ? `重新上传 （${setting_progress}%）` : '重新上传'}}</el-button>
            </el-upload>
          </div>
          <div class="model-file-item">
            <div>模型离线sdk
              <el-tooltip placement="top">
                <div slot="content">
                下载sdk后，同步下载制定模型的模型文件和模型离线配置，具体使用参考平台开发者规范
                </div>
                <i class="newiconfont icon-Info icon-up"></i>
              </el-tooltip>
            </div>
            <div @click="downloadFile(false,'/v1/blobs/static/sdk/dap-sdk.zip')">{{calcName()}}</div>
          </div>
          <div class="model-file-item"><div>模型离线配置</div><div @click="getdownloadFile()">{{calcName()}}</div> </div>
        </el-tab-pane>
        <el-tab-pane label="模型推理" name="modelReasoning" v-permission:ModelRepoList="'modelPredict.manage'">
          <div class="reasoning-container">
            <!-- 空白 -->
            <div v-if="!predictId" class="reasoning-empty" v-loading="isCreating">
              <Empty class="empty-align" @btnClick="goToSetting" btnTxt="配置模型推理任务" text="暂无推理任务" textMemo="您可以通过下方的按钮配置任务"/>
            </div>
            <!-- 模型推理任务 -->
            <div v-else class="reasoning-content">
              <div class="canvas-content">
                <!-- <el-upload
                  class="reupload-image"
                  action="#"
                  v-if="!isUploadPage"
                  :http-request="beforeUpload"
                  >
                <el-button size="small" type="primary">重新上传图片</el-button>
                </el-upload> -->
                <div class="reupload-image" v-if="!isUploadPage">
                  <el-button size="small" @click="reUpload" type="primary">重新上传图片</el-button>
                </div>
                <div class="upload-content" :style="{'width': `${maxWidth}px`,'height': `${maxHeight}px`}">
                  <el-tooltip effect="dark" v-loading="isCreating"  :disabled="versionInfo.predict_status === 'RUNNING'" content="推理服务运行中时才可进行推理" placement="top-start">
                    <el-upload
                      class="upload-demo"
                      drag
                      action="#"
                      :disabled="versionInfo.predict_status !== 'RUNNING'"
                      v-if="isUploadPage"
                      :http-request="beforeUpload"
                      accept="image/jpeg,image/jpg,image/png,image/bmp,image/tiff"
                    >
                      <i class="el-icon-upload"></i>
                      <div class="el-upload__text">
                        <p>点击或将文件拖拽到这里上传</p>
                        <p>支持扩展名：.jpg .png .bmp .jpeg .tiff, 图片大小限制在300M内</p>
                      </div>
                    </el-upload>
                  </el-tooltip>
                  <div v-show="!isUploadPage" class="reasoning-canvas-container" v-loading="imageLoading" :style="{'width': `${maxWidth }px`,'height': `${maxHeight}px`}" element-loading-background="rgba(0, 0, 0, 0.3)">
                    <div class="reasoning-canvas">
                      <canvas id="canvas" width="0" height="0"></canvas>
                    </div>
                  </div>
                </div>
              </div>
              <div class="result-content"  :style="{width: `calc(100% - ${maxWidth}px)`}">
                <div class="header-title">
                  <p>识别结果</p>
                  <span class="operate-btn" v-permission:ModelRepoList="'modelPredict.manage'" v-if="versionInfo.predict_status ==='RUNNING' ||versionInfo.predict_status ==='SUCCESS' || versionInfo.predict_status ==='PENDING' || versionInfo.predict_status ==='FAILED'" @click="checkConsole(true)">推理日志</span>
                </div>
                <div class="result-info" v-loading="imageLoading">
                  <p>调整阈值</p>
                  <div class="slider-content">
                    <el-slider @change="changeConfidenceDegree" v-model="confidenceDegree" :step="0.01" :min="0" :max="1"></el-slider>
                    <span class="slider-memo">{{confidenceDegree}}</span>
                  </div>
                  <div>
                    <el-table
                    v-if="versionInfo.model_type === 'img_classification'"
                    :data="annotationResultShow"
                    height="600px"
                    empty-text="暂无满足条件的识别结果"
                    style="width: 100%;margin-top: 10px">
                    <el-table-column
                      label="预测分类"
                      prop="tag">
                    </el-table-column>
                    <el-table-column :label="`>= 置信度${confidenceDegree}`" >
                      <template slot-scope="scope">
                        <span>{{`${scope.row.conf ? (scope.row.conf).toFixed(2) : 0}`}}</span>
                      </template>
                    </el-table-column>
                  </el-table>
                  <el-table
                    :data="annotationResultShow"
                    v-else
                    height="600px"
                    empty-text="暂无满足条件的识别结果"
                    style="width: 100%;margin-top: 10px">
                    <el-table-column type="expand">
                      <template slot-scope="props">
                        <div class="table-expend-title">
                          <p>坐标点</p>
                          <p>{{`>= 置信度${confidenceDegree}`}}</p>
                        </div>
                        <div class="table-expend-detail" v-for="(item, index) in props.row.list" :key="index">
                          <p>{{`(${item.x1},${item.y1}),(${item.x2},${item.y2})`}}</p>
                          <p>{{`${Number(item.conf).toFixed(2)}`}}</p>
                        </div>
                      </template>
                    </el-table-column>
                    <el-table-column
                      label="预测分类"
                      prop="tag">
                    </el-table-column>
                    <el-table-column
                      label="标注色">
                        <template slot-scope="scope">
                          <el-color-picker size="mini" @change="drawAnnotation" v-model="scope.row.color"></el-color-picker>
                        </template>
                    </el-table-column>
                  </el-table>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </section>
    <!-- dialogs -->
    <EditVersionInfo v-if="isEditShow" :repoId="repoId" :versionInfo="versionInfo" @closeDialog="closeVersionInfo"></EditVersionInfo>
    <!-- workbench dialogs -->
    <create-workbench ref="workbenchDialog" @create="createSetting"></create-workbench>
    <CheckLog v-if="isCheckLog" :predictStatus="predictStatus" :repoId='repoId' :versionId='versionId' :predictId='predictId' @closeDialog="checkConsole"></CheckLog>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import axios from 'axios';
import StorageService from '@/services/storage.service';
import Cookies from 'js-cookie';
import EditVersionInfo from '../components/edit-version-info.vue';
import CheckLog from '../components/check-log.vue';
import CreateWorkbench from '../../dialogs/create-workbench.vue';
import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line
import Empty from '@/view/components/empty.vue';
import tools from '@/tools';

export default {
  components: {
    EditVersionInfo, Empty, CreateWorkbench, CheckLog
  },
  data() {
    const formShow = {
      model_name: '模型名称', model_version: '模型版本', model_net: '模型网络', model_source: '来源', ai_framework_type: 'AI框架', predict_status: '推理服务状态', created_at: '创建时间', username: '创建人', model_file_type: '模型文件格式', desc: '版本信息'
    };
    return {
      versionInfo: {},
      formShow,
      activeName: 'modelFile',
      repoId: '',
      versionId: '',
      isEditShow: false,
      isUploadPage: true, // 是否在上传文件页，刚配置完在此页，否则在canvas页
      annotationResultShow: [], // 实际显示
      annotationResult: [], // 推理标注结果
      predictDetail: {}, // 推理任务详情
      predictId: '', // 推理任务id
      confidenceDegree: 0, // 置信度
      maxWidth: 880, // 图片最大宽度（即外层div宽度）
      maxHeight: 640,
      imgWidth: 0, // 图片的真实宽度
      imgHeight: 0,
      scale: 1, // 图片缩放比例（当图片大于最大宽度和高度时需要缩放）
      pointScaleX: 1, // 图标点缩放结果x
      pointScaleY: 1, // 图标点缩放结果y
      fileList: [],
      imageLoading: false, // 上传loading
      isCreating: false, // 创建服务loading
      imageUrl: '', // 图像地址
      predictTimer: null, // 推理服务状态
      isCheckLog: false,
      predictStatus: '',
      tag_file_list: [],
      setting_file_list: [],
      tag_loading: false, // 上传状态
      setting_loading: false, // 上传状态
      tag_progress: 0,
      setting_progress: 0,
    };
  },
  computed: {
    ...get('space/*'),
    calcName() {
      return function(field) { // eslint-disable-line
        let name = '下载';
        if (this.versionInfo[field]) {
          const findex = this.versionInfo[field].lastIndexOf('/');
          name = this.versionInfo[field].substring(findex + 1);
        }
        return name;
      };
    },
     // 删除按钮是否显示
    deleteShow() {
      return function(status) { // eslint-disable-line
        return status === 'READY' || status === 'SUCCESS' || status === 'STOP' || status === 'FAILED' || status === 'CANCEL';
      };
    },
  },
  created() {
    this.dynamicsizes();
    const { repoId, versionId } = this.$route.params;
    this.repoId = repoId;
    this.versionId = versionId;
    this.getVersionDetail();
  },
  beforeDestroy() {
    clearInterval(this.predictTimer);
    this.predictTimer = null;
  },

  destroyed() {
    clearInterval(this.predictTimer);
    this.predictTimer = null;
  },
  methods: {
     // 根据分辨率获取缩略图首屏数据
    dynamicsizes() {
      // 分辨率界限
      const screenBound = [768, 850, 1050, 1180, 1280, 1500, 1800, 1920, 999999];
      const index = screenBound.findIndex(item => item > window.screen.width);
      let maxWidth = 880;
      switch (index) {
        case 0:
        case 1:
          maxWidth = 400;
          break;
        case 2:
          maxWidth = 520;
          break;
        case 3:
          maxWidth = 620;
          break;
        case 4:
          maxWidth = 640;
          break;
        case 5:
          maxWidth = 740;
          break;
        case 6:
          maxWidth = 880;
          break;
        case 7:
          maxWidth = 980;
          break;
        default:
          maxWidth = 1100;
      }
      this.maxWidth = maxWidth;
    },
    // 获取版本详情
    getVersionDetail() {
      ModelRepository.getVersionDetails(this.space.id, this.repoId, this.versionId).then((res) => {
        this.versionInfo = res.data;
        this.predictId = res.data.predict_server_id;
        this.predictStatus = res.data.predict_status;
        this.predictId && res.data.predict_status === 'RUNNING' && this.getPredictDetail();
        clearInterval(this.predictTimer);
        this.predictTimer = null;
        // 这几种种状态不需要轮询
        const statusArr = ['FAILED', 'SUCCESS', 'CANCEL', 'STOP', 'PENDING', 'RUNNING', ''];
        if (!statusArr.includes(res.data.predict_status)) {
          // 未完成
          this.predictTimer = setInterval(() => {
            this.getVersionDetail();
          }, 3000);
        }
      });
    },
    // 删除版本
    deleteVersion() {
      this.$confirm(`是否确定删除版本${this.versionInfo.model_version}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        ModelRepository.deleteVersion(this.space.id, this.repoId, this.versionId).then(() => {
          this.$message({
            showClose: true,
            message: '删除成功！',
            type: 'success'
          });
          this.$router.go(-1);
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // 获取离线模型配置文件
    getdownloadFile() {
      ModelRepository.getDownloadFilePath(this.space.id, this.repoId, this.versionId).then((res) => {
        this.downloadFile(false, res.data);
      });
    },
    // 模型文件下载
    downloadFile(flag, field) {
      if (window.location.hostname === 'localhost') {
        flag ? window.open(`http://10.50.120.5:38449${this.versionInfo[field]}`) : window.open(`http://10.50.120.5:38449${field}`);
      } else {
        const localNetPath = tools.utils.getLocalNetPath();
        const originUrl = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin // eslint-disable-line
        flag ? window.open(`${originUrl}${this.versionInfo[field]}`) : window.open(`${originUrl}${field}`);
      }
    },
    // 修改版本信息
    editVersionInfo() {
      this.isEditShow = true;
    },
    closeVersionInfo(flag) {
      this.isEditShow = false;
      flag && this.getVersionDetail();
    },
    // 模型推理配置
    goToSetting() {
      this.$refs.workbenchDialog.show();
    },
    // 创建配置
    createSetting(info) {
      const params = {
        container_resource_json: info
      };
      this.isCreating = true;
      ModelRepository.createPredictTask(this.space.id, this.repoId, this.versionId, params).then(() => {
        this.$message({
          showClose: true,
          message: '模型推理任务配置成功',
          type: 'success'
        });
        this.isUploadPage = true;
        this.getVersionDetail();
      }).finally(() => {
        this.isCreating = false;
      });
    },
    // 获取推理任务详情
    getPredictDetail() {
      ModelRepository.getPredictDetail(this.space.id, this.repoId, this.versionId, this.predictId).then((res) => {
        this.predictDetail = res.data;
      });
    },
    // 重新上传
    reUpload() {
      this.isUploadPage = true;
      this.annotationResultShow = [];
      this.annotationResult = [];
      this.confidenceDegree = 0;
    },
    // 推理任务操作
    operatePredict(command) {
      // const command = 'restart | cancel | stop'
      const commandList = {
        restart: '重启',
        cancel: '取消排队',
        stop: '停止'
      };
      this.$confirm(`是否确定${commandList[command]}推理服务？`, `${commandList[command]}`, {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        ModelRepository.operatePredict(this.space.id, this.repoId, this.versionId, this.predictId, command).then(() => {
          this.$message({
            showClose: true,
            message: `模型推理任务${commandList[command]}成功`,
            type: 'success'
          });
          this.getVersionDetail();
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: `已取消${commandList[command]}`
        });
      });
    },
    // 删除推理任务
    deletePredict() {
      this.$confirm(`是否确认关闭推理服务？`, "关闭推理服务", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
        // center: true,
      }).then(() => {
        ModelRepository.deletePredict(this.space.id, this.repoId, this.versionId, this.predictId).then(() => {
          this.$message({
            showClose: true,
            message: '关闭推理服务成功',
            type: 'success'
          });
          this.getVersionDetail();
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消关闭推理服务'
        });
      });

    },
    // tab切换
    handleClick() {
      // 模型推理
      if (this.activeName === 'modelReasoning') {
        // console.log(11111);
      }
    },
     // to base64
    fileToBase64(file) {
      return new Promise(((resolve, reject) => {
        const reader = new FileReader();
        let imgResult = "";
        reader.readAsDataURL(file);
        reader.onload = function() { // eslint-disable-line
          imgResult = reader.result;
        };
        reader.onerror = function(error) {// eslint-disable-line
          reject(error);
        };
        reader.onloadend = function() {// eslint-disable-line
          resolve(imgResult);
        };
      }));
    },
     // base进行绘制
    initCanvas(file) {
      this.fileToBase64(file).then((resBase64) => {
        this.imageUrl = resBase64;
        this.drawImage();
      });
    },
    // 初始化canvas和相关事件
    drawImage(drawAnno = false) {
      var canvas = document.getElementById("canvas");
      var c = canvas.getContext("2d");
      // 声明一个img对象
      var img = new Image();
      img.src = this.imageUrl;
      // 图片加载完成后设定canvas大小并调用drawImage()方法
      img.onload = () => {
        this.imgWidth = img.width;
        this.imgHeight = img.height;
        this.transformImgSize(this.imgWidth, this.imgHeight);
        canvas.width = this.imgWidth / this.scale;
        canvas.height = this.imgHeight / this.scale;
        // scale后的图片
        this.transformPointSize(canvas.width, canvas.height);
        console.log('缩放后图片', canvas.width, canvas.height);
        c.drawImage(img, 0, 0, canvas.width, canvas.height);
        if (drawAnno) {
          this.drawAnnotation();
        }
      };
    },
    // 变化图片大小
    transformImgSize(width, height) {
      if (width > this.maxWidth && height > this.maxHeight) {
        const scaleX = width / this.maxWidth;
        const scaleY = height / this.maxHeight;
        this.scale = scaleX > scaleY ? scaleX : scaleY;
      } else if (width > this.maxWidth) {
        this.scale = width / this.maxWidth;
      } else if (height > this.maxHeight) {
        this.scale = height / this.maxHeight;
      }
      console.log('scale', this.scale);
    },
    // 标注scale变化
    transformPointSize(width, height) {
      this.pointScaleX = width / 640;
      this.pointScaleY = height / 640;
      console.log('pointScale', this.pointScaleX, this.pointScaleY);
    },
    beforeUpload(fileItem) {
      // console.log(fileItem);
      // this.isUploadPage = false; // canvas页面
      const file = fileItem.file; // eslint-disable-line
      const testmsg = /^image\/(jpeg|png|jpg|bmp|tiff)$/.test(file.type);
      const isLt5M = file.size / 1024 / 1024;
      if (!testmsg) {
        this.$message.error('上传图片格式不对!');
        return;
      }
      if (isLt5M > 300) {
        this.$message.error('上传图片大小不能超过 300MB!');
        return;
      }
      this.scale = 1;
      this.pointScale = 1;
      this.annotationResult = [];
      this.annotationResultShow = [];
      this.imageUrl = '';
      this.isUploadPage = false; // canvas页面
      this.clearCanvas();
      console.log('file', file);
      if (file.type === 'image/tiff') {
        // tif转jpg再进行识别处理
        this.tifToJpg(file);
      } else {
        // 进行图片推理
        this.toReasioning(file, true);
      }
    },
     // 清除canvas
    clearCanvas() {
      const canvas = document.getElementById("canvas");
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, canvas.width, canvas.height);
    },
    // tif转为jpg进行显示
    tifToJpg(file) {
      const fd = new FormData();
      fd.append('file', file);
      this.imageLoading = true;
      ModelRepository.tifToJpg(this.space.id, fd).then((res) => {
        let imageUrl = '';
        if (window.location.hostname === 'localhost') {
          const api = 'http://10.50.120.5:38449';
          imageUrl = `${api}${res.data.url}`;
        } else {
          imageUrl = `${window.location.origin}${res.data.url}`;
        }
        this.imageUrl = imageUrl;
        this.drawImage();
        // 进行图片推理
        this.toReasioning(file, false);
      }).catch(() => {
        this.imageLoading = false;
      });
    },
    // 进行图片推理 initFlag是否为canvas直接绘制类型
    toReasioning(file, initFlag) {
      const fd = new FormData();
      fd.append('file', file);// 传文件
      if (initFlag) {
        this.initCanvas(file);
      }
      // 进行图片上传识别
      this.imageLoading = true;
      this.confidenceDegree = 0;
      const token = StorageService.getToken();
      let imageApi = '';
      if (window.location.hostname === 'localhost') {
        imageApi = `/test${this.predictDetail.predict_url}`;
      } else {
        const localNetPath = tools.utils.getLocalNetPath();
        imageApi = window.__POWERED_BY_QIANKUN__ ? `${localNetPath}${this.predictDetail.predict_url}` : `${window.location.origin}${this.predictDetail.predict_url}` // eslint-disable-line
      }
      const headers = {
          Authorization: `Bearer ${token}`,
          AuthorizationSpace: this.space.id
        };
       // qiankun下增加此项
      if (window.__POWERED_BY_QIANKUN__|| Cookies.get('OAUTH_TYPE')) { // eslint-disable-line
        headers.AuthorizationType = Cookies.get('OAUTH_TYPE');
      }
      axios({
        url: imageApi,
        method: 'post',
        data: fd,
        headers,
      }).then((res) => {
        this.getAnnotationList(res.data || []);
      }).finally(() => {
        this.imageLoading = false;
      });
    },
    // 获取标注信息
    getAnnotationList(res) {
      // 识别结果显示
      const modelType = this.versionInfo.model_type;
      this.annotationResult = JSON.parse(JSON.stringify(res));
      if (modelType === 'img_classification') { // 图片分类
        this.annotationResultShow = res;
      } else if (modelType === 'img_detect') { // 图片检测
        const annotationResult = this.refactorData(res);
        this.annotationResultShow = annotationResult;
        this.drawAnnotation();
      }
      // console.log('识别结果', this.annotationResult);
    },
    // 数据处理
    refactorData(data) {
      const annotationResult = [];
      data.forEach((pointItem) => {
        // 数据处理
        pointItem.x1 = Number((pointItem.x1 * this.pointScaleX).toFixed(2)); // eslint-disable-line
        pointItem.y1 = Number((pointItem.y1 * this.pointScaleY).toFixed(2)); // eslint-disable-line
        pointItem.x2 = Number((pointItem.x2 * this.pointScaleX).toFixed(2)); // eslint-disable-line
        pointItem.y2 = Number((pointItem.y2 * this.pointScaleY).toFixed(2)); // eslint-disable-line
        // 识别结果显示处理
        const isHave = annotationResult.filter(item => item.tag === pointItem.tag);
        if (isHave.length) {
          isHave[0].list.push(pointItem);
        } else {
          const obj = {
            tag: pointItem.tag,
            list: [pointItem],
            color: this.randomHexColor()
          };
          annotationResult.push(obj);
        }
      });
      return annotationResult;
    },
    // 随机色
    randomHexColor() { // 随机生成十六进制颜色
      var hex = Math.floor(Math.random() * 16777216).toString(16); // 生成ffffff以内16进制数
      while (hex.length < 6) { // while循环判断hex位数，少于6位前面加0凑够6位
        hex = `0${hex}`;
      }
      return `#${hex}`; // 返回‘#'开头16进制颜色
    },
    // 改变置信度
    changeConfidenceDegree() {
      const modelType = this.versionInfo.model_type;
      if (modelType === 'img_classification') { // 图片分类
        const annotationResultShow = this.annotationResult.filter(item => item.conf >= this.confidenceDegree);
        this.annotationResultShow = JSON.parse(JSON.stringify(annotationResultShow));
      } else if (modelType === 'img_detect') { // 图片检测
        const annotationData = JSON.parse(JSON.stringify(this.annotationResult));
        const totalData = annotationData.filter(item => item.conf >= this.confidenceDegree);
        const annotationResult = this.refactorData(totalData);
        this.annotationResultShow = annotationResult;
        this.clearCanvas();
        this.drawImage(true);
      }
    },
     // 实际绘制标注
    drawAnnotation() {
      var canvas = document.getElementById("canvas");
      var context = canvas.getContext("2d");
      this.annotationResultShow.forEach((resultItem) => {
        resultItem.list.forEach((pointItem) => {
           // 绘制 四个坐标点分别为左下x1y1右上x2y2
          const originX = pointItem.x1;
          const originY = pointItem.y1;
          const width = pointItem.x2 - pointItem.x1;
          const height = pointItem.y2 - pointItem.y1;
          const color = this.annotationResultShow.filter(item => item.tag === pointItem.tag);
          context.strokeStyle = color[0].color;
          context.strokeRect(originX, originY, width, height);
          // label
          // context.fillStyle = color[0].color;
          // context.font = '14px sans-serif';
          // context.fillText(pointItem[5], originX + 2, originY + height / 2);
        });
      });
    },
    // 日志查看
    checkConsole(flag) {
      this.isCheckLog = flag;
    },
    reloadUpload(fileItem, type) {
      const rfile = fileItem.file;
      const filetype = rfile.name.substring(rfile.name.lastIndexOf('.') + 1);
      switch (type) {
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
        url = `/test/v1/blobs/stream/upload?file_name=${file.name}`;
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
        // this.form[`${type}_upload_id`] = res.data.data.file_id;
        // this.form[`${type}_upload_rule`] = res.data.data.file_id; // 仅为校验使用
        this.submitReload(res.data.data.file_id, type);
        this[`${type}_loading`] = false;
      }).catch(() => {
        this.$refs[`${type}Upload`].clearFiles();
        this[`${type}_loading`] = false;
        this[`${type}_progress`] = 0;
      });
    },
    submitReload(upload_id, file_type) {
      const params = {
        upload_id,
        file_type
      };
      ModelRepository.reloadFile(this.space.id, this.repoId, this.versionId, params).then(() => {
        this.$message.success('重新上传成功！');
        this.getVersionDetail();
      });
    },
    // 移出文件
    removeFile(file, fileList, type) {
      this[`${type}_file_list`] = [];
      this[`${type}_progress`] = 0;
    },
  }

};
</script>
<style lang="scss" scoped>
@import './index.scss';
</style>
