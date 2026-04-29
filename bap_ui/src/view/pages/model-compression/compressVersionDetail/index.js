import { get } from 'vuex-pathify';

// mixins
import DataProcessMixin from '@/view/mixins/dataProcess';

// api
import TrainMonitorService from '@/services/train-monitor.service';
import ModelCompression from '@/services/model-compression.service';
import tools from '@/tools';

export default {
  name: 'CompressVersionDetail',

  mixins: [DataProcessMixin],

  data() {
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
      train: {},
      trainConfig: {
        cpu: '0',
        gpu: '0',
        memory: '0',
      },
      activeName: 'watching',
      spaceId: '',
      trainId: '',
      projectId: '',

      // 图表数据和参数
      cpuData: [],
      cpuScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],
      gpuUsedData: [],
      gpuUsedScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],
      memoryData: [],
      memoryScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],
      gpuMemoryData: [],
      gpuMemoryScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],
      networkData: [],
      networkScale: [
        {
          dataKey: 'key',
          min: 0,
          max: 1,
          tickCount: 4,
        },
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val}`; }
        }
      ],
      workerCountData: [],
      workerCountScale: [
        {
          dataKey: 'key',
          min: 0,
          tickCount: 4,
        },
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val}`; }
        }
      ],
      gpuGroupData: [],
      gpuGroupScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],

      // 模型服务监控的变量
      servingCpu: [],
      servingGpu: [],
      servingGpuMemory: [],
      servingMemory: [],
      servingNetwork: [],
      servingQps: [],
      servingRequestAmount: [],
      servingRequestTotal: [],
      servingCpuScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],
      servingGpuUsedScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],
      servingMemoryScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],
      servingGpuMemoryScale: [
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val}%`; }
        },
        {
          dataKey: 'key',
          tickCount: 4,
        },
      ],
      servingNetworkScale: [
        {
          dataKey: 'key',
          min: 0,
          max: 1,
          tickCount: 4,
        },
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val} Mbps`; }
        }
      ],
      servingAmountScale: [
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val}个`; }
        },
        {
          dataKey: 'key',
        },
      ],
      servingTotalScale: [
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val}个`; }
        },
        {
          dataKey: 'key',
        },
      ],

      currentTime: '', // 当前时间的时间戳
      previousTime: '', // 第一期做当前时间提前一小时的时间
      step: 3, // 步长（每过多少秒请求一次数据）

      downloadAllUrl: '',
      downloadBestUrl: '',
      fileList: [],
      containerList: [],
      selectedContainer: {},
      logContent: '',
      fileCount: 0,
      timeLineOrigin: '',
      timeLineData: '',
      hasResult: false,
      tensorboardUrl: '',
      isWatchActive: 0, // 监控详情选中状态 0 概览 1 GPU
      preStatus: '', // 上次的状态
      modelCompressId: '',
      version: '',
      compressType: '', // 压缩模式，交互和编辑模式不一样
      statusList
    };
  },

  created() {
    this.modelCompressId = this.$route.params.id;
    this.version = this.$route.params.version;
    this.compressType = this.$route.params.compressType;
    if (this.compressType === 'Interaction') {
      this.init();
    } else {
      this.activeName = 'result';
      this.init();
      this.getFileList();
    }
  },
  beforeDestroy() {
    clearInterval(this.watchTimer);
    clearInterval(this.statusTimer);
    clearInterval(this.logTimer);
    this.watchTimer = null;
    this.statusTimer = null;
    this.logTimer = null;
  },
  destroyed() {
    clearInterval(this.watchTimer);
    clearInterval(this.statusTimer);
    clearInterval(this.logTimer);
    this.watchTimer = null;
    this.statusTimer = null;
    this.logTimer = null;
  },

  computed: {
    ...get('auth/*'),
    ...get('space/*'),
    timeLineHeight() {
      return this.timeLineData.length * 70;
    },
    urlPath() {
      // eslint-disable-next-line
      return function (val) {
        if (window.location.hostname === 'localhost') {
          return `http://10.50.120.5:38449${val}`;
        }
        const localNetPath = tools.utils.getLocalNetPath();
        const originUrl = window.__POWERED_BY_QIANKUN__ ? `${localNetPath}${val}` : `${window.location.origin}${val}` // eslint-disable-line
        return originUrl;
      };
    },
    statusIcon() {
      const list = this.statusList.find(item => item.code === this.train.status);
      return list ? list.icon : '';
    },
  },

  methods: {
    init() {
      this.spaceId = this.space.id;
      this.getTraninBaseInfo();
    },
    handleClick() {
      if (JSON.stringify(this.selectedContainer) === '{}') {
        return;
      }
      switch (this.activeName) {
        case 'watching':
          clearInterval(this.logTimer);
          this.logTimer = null;
          // 获取监控数据
          this.watchingInitail();
          break;
        case 'result':
          clearInterval(this.logTimer);
          this.logTimer = null;
          clearInterval(this.watchTimer);
          this.watchTimer = null;
          // 获取日志
          this.getFileList();
          break;
        case 'log':
          clearInterval(this.watchTimer);
          this.watchTimer = null;
          // 获取日志
          this.toGetLogs();
          break;
        default:
          clearInterval(this.logTimer);
          this.logTimer = null;
          clearInterval(this.watchTimer);
          this.watchTimer = null;
      }
    },
    // 获取训练信息
    getTraninBaseInfo() {
      ModelCompression.getCompressionDetail(this.spaceId, this.modelCompressId, this.version).then((res) => {
        this.train = res.data;
        res.data.container_resource_json ? this.trainConfig = res.data.container_resource_json : null;
        if (this.compressType === 'Edit') return; // 编辑模式不需要以下流程
        // 若当前训练未完成，就定时刷新训练状态，训练完成后显示训练结果
        clearInterval(this.statusTimer);
        this.statusTimer = null;
        // 这三种状态不需要轮询
        if (res.data.status !== 'FAILED' && res.data.status !== 'SUCCESS' && res.data.status !== 'READY') {
          this.statusTimer = setInterval(() => {
            this.getTraninBaseInfo();
            this.hasResult = false;
          }, 10000);
        }
        // 获取容器列表
        if (JSON.stringify(this.selectedContainer) === '{}') {
          this.getLogList();
        }
        // 如果状态发生更换, 第一次肯定请求
        if (this.preStatus !== res.data.status && this.preStatus !== '') {
          this.getLogList();
          this.preStatus = res.data.status;
        }
        // 首次上个状态赋值
        if (this.preStatus === '') {
          this.preStatus = res.data.status;
        }
        // 成功时候获取文件
        if (res.data.status === 'SUCCESS') {
          this.getFileList();
          clearInterval(this.statusTimer);
          this.statusTimer = null;
        }
      });
    },
    // 获取当前时间的时间戳
    getCurrentTime() {
      return new Date().getTime();
    },

    // 打开监控
    watchingInitail() {
      // 获取必要参数
      this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
      this.previousTime = (this.getCurrentTime() - 5 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
      this.step = 3; // 单位是秒
      this.getTrainWatchingData();
      // this.watchTimer = setInterval(() => {
      //   // 调用训练的监控接口
      //   // 获取必要参数
      //   this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
      //   this.previousTime = (this.getCurrentTime() - 5 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
      //   this.step = 3; // 单位是秒
      //   this.getTrainWatchingData();
      // }, 10000);
    },

    // 获取训练的监控数据
    getTrainWatchingData() {
      const newData = {
        start: this.previousTime,
        end: this.currentTime,
        step: this.step
      };

      TrainMonitorService.getTrainWatchingData(this.space.id, this.selectedContainer.pod_name, this.selectedContainer.container_name, newData).then((res) => {
        if (res.monitor_cpu.result.length) {
          const cpuData = res.monitor_cpu.result[0].values;
          this.cpuData = this.reformData_line_second(cpuData);
        } else {
          this.cpuData = this.getEmptyData();
        }
        if (res.monitor_gpu.result.length) {
          const gpuData = res.monitor_gpu.result[0].values;
          this.gpuUsedData = this.reformData_line_second(gpuData);
        } else {
          this.gpuUsedData = this.getEmptyData();
        }
        if (res.monitor_memory.result.length) {
          const memoryData = res.monitor_memory.result[0].values;
          this.memoryData = this.reformData_line_second(memoryData);
        } else {
          this.memoryData = this.getEmptyData();
        }
        if (res.monitor_gpu_memory.result.length) {
          const gpuMemoryData = res.monitor_gpu_memory.result[0].values;
          this.gpuMemoryData = this.reformData_line_second(gpuMemoryData);
        } else {
          this.gpuMemoryData = this.getEmptyData();
        }
        if (res.monitor_worker_count.result.length) {
          const workerCountData = res.monitor_worker_count.result[0].values;
          this.workerCountData = this.reformData_line_second(workerCountData);
        } else {
          this.workerCountData = this.getEmptyData();
        }
        if (res.monitor_network_in.result.length && res.monitor_network_out.result.length) {
          const downloadData = res.monitor_network_in.result[0].values;
          const uploadData = res.monitor_network_out.result[0].values;
          this.networkData = this.reformData_twoLine_second(uploadData, downloadData, '下载速率', '上传速率');
        } else {
          const downloadData = this.getEmptyData_twoline();
          const uploadData = this.getEmptyData_twoline();
          this.networkData = this.reformData_twoLine_second(uploadData, downloadData, '下载速率', '上传速率');
        }
        clearInterval(this.watchTimer);
        this.watchTimer = null;
        if (['RUNNING'].includes(this.train.status)) {
          this.watchTimer = setInterval(() => {
            // 调用训练的监控接口
            // 获取必要参数
            this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
            this.previousTime = (this.getCurrentTime() - 5 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
            this.step = 3; // 单位是秒
            this.getTrainWatchingData();
          }, 10000);
        }
      });
    },

    // 获取运行成功的训练的结果
    getFileList() {
      ModelCompression.getFileResult(this.space.id, this.modelCompressId, this.version).then((res) => {
        if (res.data.length) {
          this.fileList = res.data || [];
          this.fileCount = res.data.length || 0;
          this.hasResult = true;
        }
      });
    },

    // 获取容器列表
    getLogList() {
      ModelCompression.getLogList(this.space.id, this.modelCompressId, this.version).then((res) => {
        if (res.data.length) {
          this.containerList = res.data;
          const data = res.data[0];
          this.selectedContainer = data;
          if (this.activeName === 'watching') {
            // 获取监控数据
            this.watchingInitail();
          } else if (this.activeName === 'log') {
            // 获取日志
            this.toGetLogs();
          }
        }
      });
    },
    // 日志逻辑
    toGetLogs() {
      if (['RUNNING'].includes(this.train.status)) {
        this.getLogContent();
        this.refreshLog();
      } else if (['SUCCESS', 'FAILED'].includes(this.train.status)) {
        this.getLogContent();
      }
    },
    // 获取某个容器的服务日志
    getLogContent() {
      ModelCompression.getLogContent(this.space.id, this.modelCompressId, this.version, this.selectedContainer.pod_name, this.selectedContainer.container_name).then((res) => {
        this.logContent = res.data.log;
        this.logScrollBottom();
      });
    },

    // 定时刷新日志
    refreshLog() {
      this.logTimer = setInterval(() => {
        this.getLogContent();
      }, 5000);
    },

    // 日志滚动到最底部
    logScrollBottom() {
      const logEl = this.$refs.log;
      logEl.scrollTop = logEl.scrollHeight;
    },

    changeSelection() {
      const target = this.containerList.find(item => item.container_name === this.selectedContainer);
      this.selectedContainer = target;
      this.getLogContent();
    },

    // 停止训练并跳转到项目详情页
    stopTrain() {
      // const action = { action: 'stop' };
      this.$confirm('您确定要终止该训练？', '终止训练', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
        closeOnClickModal: false,
      }).then(() => {
        ModelCompression.stopModelCompression(this.space.id, this.modelCompressId, this.version).then(() => {
          this.$message({
            showClose: true,
            message: '终止成功',
            type: 'success'
          });
          clearInterval(this.watchTimer);
          clearInterval(this.statusTimer);
          clearInterval(this.logTimer);
          this.watchTimer = null;
          this.statusTimer = null;
          this.logTimer = null;
          this.selectedContainer = {};
          // 获取详情
          this.activeName = 'watching';
          this.init();
        });
      });
    },
    // 删除项目
    deleteConfirm() {
      this.$confirm(`是否确定删除该版本？`, '删除', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
        closeOnClickModal: false,
      }).then(() => {
        ModelCompression.deleteModelVersion(this.space.id, this.modelCompressId, this.version).then(() => {
          this.$message({
            showClose: true,
            message: '版本删除成功！',
            type: 'success'
          });
          clearInterval(this.watchTimer);
          clearInterval(this.statusTimer);
          clearInterval(this.logTimer);
          this.watchTimer = null;
          this.statusTimer = null;
          this.logTimer = null;
          this.selectedContainer = {};
          this.goBack();
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // 取消排队
    cancelTrain() {
      ModelCompression.cancelModelCompression(this.space.id, this.modelCompressId, this.version).then(() => {
        this.$message({
          showClose: true,
          message: '取消排队成功',
          type: 'success'
        });
        clearInterval(this.watchTimer);
        clearInterval(this.statusTimer);
        clearInterval(this.logTimer);
        this.watchTimer = null;
        this.statusTimer = null;
        this.logTimer = null;
        this.selectedContainer = {};
        // 获取详情
        this.activeName = 'watching';
        this.init();
      });
    },

    // 返回上一页
    goBack() {
      this.$router.go(-1);
    }
  },
};
