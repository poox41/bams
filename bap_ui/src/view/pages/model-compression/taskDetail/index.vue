<!--
 * @Description: 任务详情
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-25 11:02:06
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-13 17:02:13
-->
<template>
  <div class="compression-task-detail dataset_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">{{$route.params.breadLabel}}</div>
      </div>
      <!-- <el-button size="small">删除版本</el-button> -->
      <div class="operate-box">
        <ul class="button-list" v-permission:ModelCompression="'modelCompress.manage'">
          <div class="task_status" v-if="statusName">
            <span>任务状态：</span>
            <i class="newiconfont icon-Dot-01" :class="statusIcon"></i>
            <span class="result">{{statusName}}</span>
          </div>
          <li class="item close_config" @click="editCommand('CANCEL')" v-if="workbenchDetail.workbench_status ==='WAITING'">
            <svg>
              <use xlink:href="#icon_workbench_red"></use>
            </svg>取消排队
          </li>
          <li class="item close_config" @click="editCommand('STOP')" v-if="workbenchDetail.workbench_status ==='PENDING' || workbenchDetail.workbench_status ==='RUNNING' || workbenchDetail.workbench_status ==='CREATING'">
            <svg>
              <use xlink:href="#icon_workbench_red"></use>
            </svg>停止工作台
          </li>
          <li class="item close_config" @click="closeWorkbenchConfirm" v-if="workbenchDetail.workbench_status==='STOP' || workbenchDetail.workbench_status==='CANCEL' || workbenchDetail.workbench_status==='SUCCESS' ||  workbenchDetail.workbench_status==='FAILED'">
            <svg>
              <use xlink:href=" #icon_workbench_red">
              </use>
            </svg>关闭工作台
          </li>
          <li class="item set_config" @click="editCommand('WAITING')" v-if="workbenchDetail.workbench_status === 'STOP'">
            <svg>
              <use xlink:href="#icon_config"></use>
            </svg>重启工作台
          </li>
          <li class="item start_config" @click="startWorkbench" v-if="workbenchDetail.workbench_status==='RUNNING'">
            <svg>
              <use xlink:href="#icon_workbench"></use>
            </svg>打开工作台
          </li>
          <li class="item set_config" @click="createWorkbenchDialog" v-if="!workbenchDetail.id || workbenchDetail.workbench_status==='READY'">
            <svg>
              <use xlink:href="#icon_config"></use>
            </svg>配置工作台
          </li>
          <li class="item start_config" v-if="compress_type === 'Edit' && workbenchDetail.workbench_status === 'RUNNING'" @click="getResult(true)">获取执行结果</li>
          <li class="item start_config" v-if="compress_type === 'Interaction' && workbenchDetail.workbench_status === 'RUNNING'" @click="createCompressionTask">执行压缩任务</li>

        </ul>
      </div>
    </div>
    <section class="baseInfo">
      <h3>基本信息</h3>
      <div class="grid_content">
        <div v-for="(item,i) in formShow" :key="i" :class="{longLabel:i === 'id', 'div-align': i === 'desc'}">
          <p>{{item}}</p>
          <el-tooltip effect="dark" disabled :content="modelDetail[i] ? modelDetail[i].toString() : '-'" placement="top-start">
            <span v-if="i === 'compress_type'">{{modelDetail[i] | compress_type}}</span>
            <span v-else-if="i === 'model_precision'">{{modelDetail[i] | to_fixed_two}}</span>
            <span v-else-if="i === 'dataset'">{{modelDetail[i] && modelDetail[i].name}}</span>
            <span v-else-if="i === 'framework'">{{modelDetail[i] && modelDetail[i].name}}</span>
            <span v-else>{{modelDetail[i]}}</span>
          </el-tooltip>
        </div>
      </div>
    </section>
    <div class="table_list">
      <div class="table_module">
        <div class="table_header">
          <div class="table_name">
            <span>版本列表</span>
          </div>
          <div class="">
            <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索版本号" class="search" size="small" />
          </div>
        </div>
        <el-table :data="tableData" :empty-text="emptyText" style="width: 100%">
          <el-table-column prop="compress_version" label="版本号">
          </el-table-column>
          <el-table-column prop="strategy" width="160px" label="压缩类型">
            <template slot-scope="scope">{{ scope.row | compression_strategy }}</template>
          </el-table-column>
          <el-table-column prop="model_version" label="压缩来源">
            <template slot-scope="scope">{{ scope.row.compress_source | compress_source }}</template>
          </el-table-column>
          <el-table-column label="精确度">
            <template slot-scope="scope">{{ scope.row | to_business_fixed_two('model_precision') }}</template>
          </el-table-column>
          <el-table-column label="准确度">
            <template slot-scope="scope">{{ scope.row | to_business_fixed_two('model_accuracy') }}</template>
          </el-table-column>
          <el-table-column label="压缩效果">
            <template slot-scope="scope">{{scope.row | to_business_fixed_two('model_compression') }}</template>
          </el-table-column>
          <!-- <el-table-column
            label="执行时间"
            width="110">
              <template slot-scope="scope">{{ scope.row.running_time | seconds_filter}}</template>
          </el-table-column> -->
          <el-table-column label="状态" width="190">
            <template slot-scope="scope">
              <p class="status-algorithm">
                <i class="newiconfont icon-Dot-01 icon-running icon-item" :class="{'icon-warning': scope.row.status === 'PENDING','icon-error': scope.row.status === 'FAILED','icon-stop': scope.row.status === 'STOP' || scope.row.status === 'WAITING', 'icon-success': scope.row.status === 'SUCCESS'}"></i>
                <span>{{ scope.row.status | train_status_filter }} </span>
                <el-tooltip placement="top" :key="scope.row.id" :disabled="scope.row.status !== 'FAILED'" effect="dark" :content="scope.row.train_msg || '-'">
                  <i v-if="scope.row.status  === 'FAILED'" class="newiconfont icon-Info icon-failed"></i>
                </el-tooltip>
              </p>
            </template>
          </el-table-column>
          <el-table-column label="创建时间" width="150px" sortable>
            <template slot-scope="scope">{{ scope.row.created_at | unix_date}}</template>
          </el-table-column>
          <el-table-column label="操作" width="260">
            <template slot-scope="scope">
              <div class="check_box">
                <el-button v-if="scope.row.compress_source !== 'model_version'" @click="goToCompressionDetail(scope.row)" type="primary" size="mini">详情</el-button>
                <el-button v-permission:ModelCompression="'modelCompress.manage'" @click="stopWork(scope.row)" type="primary" size="mini" v-if="stopShow(scope.row.status)" class="btn-item-operate">终止</el-button>
                <el-button v-permission:ModelCompression="'modelCompress.manage'" @click="cancelModel(scope.row)" type="primary" size="mini" v-if="waitingShow(scope.row.status)" class="btn-item-operate">取消排队</el-button>
                <el-button v-permission:ModelCompression="'modelCompress.manage'" @click="deleteCompression(scope.row)" type="danger" size="mini" :disabled="scope.row.compress_source === 'model_version'" v-if="deleteShow(scope.row.status)">删除</el-button>
                <el-button v-permission:ModelCompression="'modelCompress.manage'" @click="atchiveModel(true, scope.row)" type="primary" size="mini" :disabled="isCanArchive(scope.row)" v-if="scope.row.status === 'SUCCESS'">模型归档</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
    <!-- 分页器 -->
    <div class="pagination" v-show="total">
      <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="total" :currentPage="currentPage" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
    <!-- workbench dialogs -->
    <create-workbench ref="workbenchDialog" @create="createSetting"></create-workbench>
    <!--模型归档 dialogs -->
    <ModelArchive v-if="isModelArchive" ref="modelArchive" @close="atchiveModel" :modelCompressId="modelCompressId" :versionInfo="versionInfo"></ModelArchive>
    <!--获取执行结果 dialogs -->
    <RunningResult v-if="isGetResult" ref="modelArchive" @close="getResult" :modelCompressId="modelCompressId"></RunningResult>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import CreateWorkbench from '../../dialogs/create-workbench.vue';
import ModelArchive from './modelArchive.vue';
import RunningResult from './runningResult.vue';
// eslint-disable-next-line
import ModelCompression from '@/services/model-compression.service';
import tools from '@/tools';

export default {
  data() {
    const formShow = {
      source_model_name: '模型名称', compress_type: '压缩模式', compress_template: '模型算法', framework: '模型框架', dataset: '数据集', model_precision: '精度'
    };
    const statusList = [{
      code: 'READY',
      name: '等待创建',
      icon: 'icon-stop'
    }, {
      code: 'WAITING',
      name: '任务排队中',
      icon: 'icon-stop'
    }, {
      code: 'CREATING',
      name: '任务创建中',
      icon: 'icon-running'
    }, {
      code: 'PENDING',
      name: '运行异常',
      icon: 'icon-warning'
    }, {
      code: 'RUNNING',
      name: '任务运行中',
      icon: 'icon-running'
    }, {
      code: 'STOP',
      name: '任务终止',
      icon: 'icon-stop'
    }, {
      code: 'CANCEL',
      name: '取消排队',
      icon: 'icon-stop'
    }, {
      code: 'SUCCESS',
      name: '任务完成',
      icon: 'icon-success'
    }, {
      code: 'FAILED',
      name: '任务失败',
      icon: 'icon-error'
    }];
    return {
      formShow,
      tableData: [],
      modelCompressId: '', // 压缩项目id
      editType: 'create',
      modelDetail: {}, // 压缩项目详情
      // 工作台详情
      workbenchDetail: {},
      timer: null,
      tableLoading: false,
      listTimer: null,
      emptyText: '暂无数据',
      search: '',
      compress_type: '',
      total: 0,
      currentPage: 1,
      pageSize: 10,
      curStatus: '',
      versionInfo: {},
      isModelArchive: false, // 是否归档
      isGetResult: false,
      statusList
    };
  },
  components: {
    CreateWorkbench, ModelArchive, RunningResult
  },
  computed: {
    ...get('space/*'),
    statusName() {
      const list = this.statusList.find(item => item.code === this.workbenchDetail.workbench_status);
      return list ? list.name : '';
    },
    statusIcon() {
      const list = this.statusList.find(item => item.code === this.workbenchDetail.workbench_status);
      return list ? list.icon : '';
    },
    calcStatus() {
      return function (status) { // eslint-disable-line
        const statusArr = ['ready', 'creating', 'pending', 'running', 'insufficient'];
        return statusArr.includes(status);
      };
    },
    // 是否可查看详情
    isCanCheck() {
      return function (status) { // eslint-disable-line
        const statusArr = ['running', 'completed', 'success', 'failed'];
        return statusArr.includes(status);
      };
    },
    // 运行or停止
    statusTxt() {
      return function (status) { // eslint-disable-line
        const statusRuning = ['ready'];
        const statusStop = ['creating', 'pending', 'running', 'insufficient'];
        return statusRuning.includes(status) ? '运行' : statusStop.includes(status) ? '停止' : '';
      };
    },
    // 删除按钮是否显示
    deleteShow() {
      return function (status) { // eslint-disable-line
        return status === 'READY' || status === 'SUCCESS' || status === 'STOP' || status === 'FAILED' || status === 'CANCEL';
      };
    },
    // 取消排队是否显示
    waitingShow() {
      return function (status) { // eslint-disable-line
        return status === 'WAITING';
      };
    },
    // 终止按钮是否显示
    stopShow() {
      return function (status) { // eslint-disable-line
        return status === 'CREATING' || status === 'RUNNING';
      };
    },
    // 是否可以模型归档
    isCanArchive() {
      return function (row) { // eslint-disable-line
        let flag = false;
        if (row.strategy === 'custom' || row.strategy === 'distilling' || row.strategy === 'quantization' || (row.strategy === 'pruning' && row.compress_parameter.mode === 'FineTuning')) {
          flag = true;
        }
        return !flag;
      };
    }
  },
  created() {
    this.init();
  },
  beforeDestroy() {
    clearInterval(this.listTimer);
    this.listTimer = null;
    clearInterval(this.timer);
    this.timer = null;
  },
  methods: {
    // 页面初始化
    init() {
      this.modelCompressId = this.$route.params.id;
      // 获取详情
      this.getModelDetail();
      // 获取压缩版本列表
      this.getModelVersionList();
      // 获取工作台状态
      this.getWorkbenchDetail(false);
      this.listTimer = setInterval(() => {
        this.getModelVersionList();
      }, 10000);
    },
    reset(v) {
      if (!v) {
        this.searchData();
      }
    },
    searchData() {
      this.pageSize = 10;
      this.currentPage = 1;
      this.getModelVersionList();
    },
    // 新建工作台
    createWorkbenchDialog() {
      this.$refs.workbenchDialog.show();
    },
    // 配置工作台
    createSetting(info) {
      const params = {
        container_resource_json: info
      };
      ModelCompression.createWorkbench(this.space.id, this.modelCompressId, params).then((res) => {
        // this.$message({
        //   showClose: true,
        //   message: '工作台配置成功',
        //   type: 'success'
        // });
        this.getWorkbenchDetail();
        this.WorkbenchStatus(res.data.workbench_status);
      });
    },
    // 打开工作台
    startWorkbench() {
      let jupyterUrl = this.workbenchDetail.jupyter_url;
      if (window.location.hostname === 'localhost') {
        jupyterUrl = `http://10.50.120.5:38449${jupyterUrl}`;
      } else {
        // 判断当前url是否完整
        if (jupyterUrl.search('^((https|http)://)') === -1) { // eslint-disable-line
          const localNetPath = tools.utils.getLocalNetPath();
          const originUrl = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin // eslint-disable-line
          jupyterUrl = `${originUrl}${jupyterUrl}`;
        }
      }
      // 一般为当前主机ip
      if (jupyterUrl) {
        window.open(jupyterUrl, '_blank');
      } else {
        this.$message({
          showClose: true,
          message: `工作台状态准备中！`,
          type: 'success'
        });
      }
    },
    // 获取工作台状态
    getWorkbenchDetail(flag = true) {
      ModelCompression.getWorkbenchStatus(this.space.id, this.modelCompressId).then((res) => {
        if (res.data) {
          this.workbenchDetail = JSON.parse(JSON.stringify(res.data));
          clearInterval(this.timer);
          flag && this.WorkbenchStatus(res.data.workbench_status);
        }
      });
    },
    // 工作台启动中提示信息
    WorkbenchStatus(status) {
      let message;
      switch (status) {
        case 'CREATING':
          message = {
            showClose: true,
            message: '任务创建中！',
            type: 'success'
          };
          break;
        case 'READY':
          message = {
            showClose: true,
            message: '准备创建！',
            type: 'success'
          };
          break;
        case 'WAITING':
          message = {
            showClose: true,
            message: '排队中',
            type: 'warning'
          };
          break;
        case 'PENDING':
          message = {
            showClose: true,
            message: '资源不足',
            type: 'warning'
          };
          break;
        case 'RUNNING':
          message = {
            showClose: true,
            message: '任务运行中！',
            type: 'success'
          };
          clearInterval(this.timer);
          break;
        case 'FAILED':
          message = {
            showClose: true,
            message: '任务失败！',
            type: 'error'
          };
          clearInterval(this.timer);
          break;
        case 'CANCEL':
          message = {
            showClose: true,
            message: '任务已删除',
            type: 'warning'
          };
          clearInterval(this.timer);
          break;
        case 'STOP':
          message = {
            showClose: true,
            message: '任务终止',
            type: 'warning'
          };
          clearInterval(this.timer);
          break;
        default:
          message = {};
          break;
      }
      if (this.curStatus !== status) {
        if (JSON.stringify(message) !== '{}') {
          this.$message(message);
        }
      }
      this.curStatus = status;
      if (status === 'WAITING' || status === 'CREATING' || status === 'PENDING') {
        this.timer = setInterval(() => {
          this.getWorkbenchDetail();
        }, 3000);
      }
    },
    // 关闭工作台
    closeWorkbenchConfirm() {
      this.$confirm('您确定关闭当前工作台吗？', '关闭工作台', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
        closeOnClickModal: false,
      }).then(() => {
        this.closeWorkbenchStatus('stop');
      }).catch(() => {
        console.log('操作已取消');
      });
    },
    // 关闭工作台
    closeWorkbenchStatus(status) {
      ModelCompression.closeWorkbench(this.space.id, this.modelCompressId, this.workbenchDetail.id).then((res) => {
        if (res) {
          this.getWorkbenchDetail();
          if (status === 'stop') {
            this.$message({
              showClose: true,
              message: '工作台已关闭！',
              type: 'warning'
            });
          } else {
            this.$message({
              showClose: true,
              message: '工作台启动成功！',
              type: 'success'
            });
          }
        }
      });
    },
    // 更新命令
    editCommand(status) {
      const params = { status };
      ModelCompression.updateWorkbenchStatus(this.spaceId, this.modelCompressId, this.workbenchDetail.id, params).then((res) => {
        if (res) {
          this.getWorkbenchDetail();
        }
      });
    },
    // 执行压缩任务
    createCompressionTask() {
      this.$router.push({
        name: 'CreateCompressionTask',
        params: {
          id: this.modelCompressId,
        }
      });
    },
    // 获取执行结果
    getResult(flag) {
      this.isGetResult = flag;
    },
    // 模型归档
    atchiveModel(flag, item) {
      this.isModelArchive = flag;
      this.versionInfo = item;
    },
    // 获取压缩项目详情
    getModelDetail() {
      ModelCompression.getModelDetail(this.space.id, this.modelCompressId).then((res) => {
        this.modelDetail = res.data;
        this.compress_type = res.data.compress_type;
      });
    },
    // 获取压缩版本列表
    getModelVersionList() {
      this.tableLoading = true;
      const params = {
        page: this.currentPage,
        limit: this.pageSize,
        compress_version: this.search
      };
      ModelCompression.getModelVersionList(this.space.id, this.modelCompressId, params).then((res) => {
        this.tableData = res.data;
        this.total = res.total_count;
      }).finally(() => {
        this.tableLoading = false;
      });
    },
    // pagesize修改
    handleSizeChange(pageSize) {
      this.limit = pageSize;
      this.handleCurrentChange(this.currentPage);
    },
    // 分页跳转
    handleCurrentChange(page) {
      this.currentPage = page;
      this.getModelVersionList();
    },
    // 创建压缩版本
    createCompressDialog() {
      this.$refs.createVersion.show();
    },
    // 关闭弹框
    closeDialog(isFreshList) {
      // 刷新列表
      isFreshList ? this.getModelVersionList() : null;
    },
    // 版本任务终止
    stopWork(row) {
      ModelCompression.stopModelCompression(this.space.id, this.modelCompressId, row.id).then(() => {
        this.$message({
          showClose: true,
          message: '终止成功',
          type: 'success'
        });
        this.getModelVersionList();
      });
    },
    // 版本取消排队
    cancelModel(row) {
      ModelCompression.cancelModelCompression(this.space.id, this.modelCompressId, row.id).then(() => {
        this.$message({
          showClose: true,
          message: '取消排队成功',
          type: 'success'
        });
        this.getModelVersionList();
      });
    },
    // 查看压缩版本详情
    goToCompressionDetail(row) {
      this.$router.push({
        name: 'CompressVersionDetail',
        params: {
          id: this.modelCompressId,
          compressType: this.modelDetail.compress_type,
          version: row.id
        },
      });
    },
    // 删除压缩版本
    deleteCompression(item) {
      this.$confirm(`是否确定删除版本${item.compress_version}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        ModelCompression.deleteModelVersion(this.space.id, this.modelCompressId, item.id).then(() => {
          this.getModelVersionList();
          this.$message({
            showClose: true,
            message: '版本删除成功！',
            type: 'success'
          });
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // 返回
    goBack() {
      this.$router.push({
        name: 'ModelCompression'
      });
    }
  }
};
</script>
<style lang="scss" scoped>
.compression-task-detail {
  .head-form {
    justify-content: space-between;
    .title_box {
      width: auto;
    }
  }
  .task-detail-info {
    font-size: 14px;
    background: #fff;
    padding: 15px 15px 10px 58px;
    position: relative;
    display: flex;
    .iconfont-back {
      position: absolute;
      top: 24px;
      left: 20px;
      cursor: pointer;
    }
    .basic-info-item {
      width: calc(100% - 500px);
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      .info-item {
        display: flex;
        width: 200px;
        height: 34px;
        line-height: 34px;
        margin-right: 5px;
      }
      .item-name {
        display: block;
        width: 60px;
        color: #3d444f;
        margin-right: 10px;
        font-weight: bold;
        text-align: left;
      }
      .item-value {
        color: #595f69;
        width: 130px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    }
  }
  .operate-box {
    .button-list {
      // width: 1000px;
      // width: 100%;
      // flex: 1;
      height: 30px;
      margin-top: 6px;
      box-sizing: border-box;
      display: flex;
      justify-content: flex-end;
      .task_status {
        display: flex;
        align-items: center;
        font-size: 14px;
        font-weight: 400;
        color: rgba(0, 0, 0, 0.45);
        .icon-Dot-01 {
          font-size: 16px;
        }
        &::after {
          content: '';
          display: block;
          width: 1px;
          height: 30px;
          background: rgba(0, 0, 0, 0.09);
          margin: 0 20px;
        }
        .result {
          margin-left: 10px;
          color: rgba(0, 0, 0, 0.65);
        }
      }
      .item {
        padding: 0 10px;
        height: 28px;
        line-height: 28px;
        font-size: 12px;
        text-align: center;
        cursor: pointer;
        border-radius: 2px;
        overflow: hidden;
        // margin-left: 10px;
        float: right;
        &:last-child {
          margin-left: 0;
        }
        svg {
          width: 18px;
          height: 18px;
          margin-top: 5px;
          margin-right: 5px;
          float: left;
        }
      }
      // .set-config{
      //   width: 90px;
      //   color: #fff;
      //   background-color: #18B073;
      //   border: 1px solid #18B073;
      //   margin-right: 5px;
      // }
      // .start-config{
      //   width: 90px;
      //   color: #18B073;
      //   background-color: #fff;
      //   border: 1px solid #18B073;
      //   margin-right: 5px;
      // }
      // .push-algor{
      //   width: 75px;
      //   color: #F0B764;
      //   background-color: #fff;
      //   border: 1px solid #F0B764;
      //   margin-right: 5px;
      // }
      // .close-config{
      //   width: 90px;
      //   color: #f56c6c;
      //   background-color: #fff;
      //   border: 1px solid #f56c6c;
      //   margin-right: 5px;
      // }
      // .insufficient{
      //   padding: 0 10px;
      //   color: #f56c6c;
      //   background-color: #fff;
      //   border: 1px solid #f56c6c;
      //   margin-right: 5px;
      // }
      // .push_algor{
      //     width: 75px;
      //     color: #F0B764;
      //     background-color: #fff;
      //     border: 1px solid #F0B764;
      //   }
      .set_config {
        width: 90px;
        color: #fff;
        background-color: #18b073;
        border: 1px solid #18b073;
        margin-right: 5px;
      }
      .start_config {
        width: 90px;
        color: #18b073;
        background-color: #fff;
        border: 1px solid #18b073;
        margin-right: 5px;
      }
      .close_config {
        width: 90px;
        color: #f56c6c;
        background-color: #fff;
        border: 1px solid #f56c6c;
        margin-right: 5px;
      }
      .insufficient {
        padding: 0 10px;
        color: #f56c6c;
        background-color: #fff;
        border: 1px solid #f56c6c;
        margin-right: 5px;
      }
    }
  }
  .task-detail-content {
    margin-top: 15px;
  }
  .status-algorithm {
    display: flex;
    align-items: center;
  }
}
</style>
