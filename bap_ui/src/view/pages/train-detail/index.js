import { get } from 'vuex-pathify';

// mixins
import DataProcessMixin from '@/view/mixins/dataProcess';

// api
import TrainService from '@/services/train.service';
// api
import ProjectService from '@/services/project.service';
import TrainMonitorService from '@/services/train-monitor.service';

import CreateWorkbench from '../dialogs/create-workbench.vue';

export default {
  name: 'TrainDetail',

  mixins: [DataProcessMixin],
  components: { CreateWorkbench },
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
      statusList
    };
  },

  created() {
    this.trainId = this.$route.params.id;
    this.init();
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
    statusIcon() {
      const list = this.statusList.find(item => item.code === this.train.running_status);
      return list ? list.icon : '';
    },
    resultStatus() {
      switch (this.train.running_status) {
        case 'FAILED':
          return '任务失败, 暂无可下载模型';
        case 'STOP':
          return '任务终止, 暂无可下载模型';
        case 'CANCEL':
          return '任务取消, 暂无可下载模型';
        case 'PENDING':
          return '任务异常, 暂无可下载模型';
        default:
          return '正在训练中...';
      }
    }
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
      TrainService.get(this.spaceId, this.trainId).then((res) => {
        this.train = res.data;
        res.data.container_resource_json ? this.trainConfig = res.data.container_resource_json : null;
        // 若当前训练未完成，就定时刷新训练状态，训练完成后显示训练结果
        clearInterval(this.statusTimer);
        this.statusTimer = null;
        // 这三种状态不需要轮询
        if (res.data.running_status !== 'FAILED' && res.data.running_status !== 'SUCCESS' && res.data.running_status !== 'READY') {
          clearInterval(this.watchTimer);
          clearInterval(this.statusTimer);
          clearInterval(this.logTimer);
          this.watchTimer = null;
          this.statusTimer = null;
          this.logTimer = null;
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
        if (this.preStatus !== res.data.running_status && this.preStatus !== '') {
          this.getLogList();
          this.preStatus = res.data.running_status;
        }
        // 首次上个状态赋值
        if (this.preStatus === '') {
          this.preStatus = res.data.running_status;
        }
        // 成功时候获取文件
        if (res.data.running_status === 'SUCCESS') {
          this.getFileList(res.data.downloads || []);
          clearInterval(this.statusTimer);
          this.statusTimer = null;
        }
      });
    },

    // // 监控详情选中状态
    // selectWatchStatus(num) {
    //   this.isWatchActive = num;
    //   if (num === 1 && this.trainConfig.gpu > 0) {
    //     clearInterval(this.watchTimer);
    //     clearInterval(this.gpuWatchTimer);
    //     this.watchTimer = null;
    //     this.gpuWatchTimer = null;
    //     this.getGpuWatchingInfo();
    //   } else {
    //     clearInterval(this.watchTimer);
    //     clearInterval(this.gpuWatchTimer);
    //     this.watchTimer = null;
    //     this.gpuWatchTimer = null;
    //     this.watchingInitail();
    //   }
    // },
    // 初始化iframe
    // initFrame() {
    //   const frame = this.$refs.tenserboardIframe;
    //   frame.setAttribute('sandbox', 'allow-same-origin allow-scripts allow-popups');
    //   frame.setAttribute('seamless', true);
    // },

    // 获取当前时间的时间戳
    getCurrentTime() {
      return new Date().getTime();
    },

    // getGpuWatchingInfo() {
    //   // 获取必要参数
    //   this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
    //   this.previousTime = (this.getCurrentTime() - 5 * 60 * 1000) / 1000; // 五分钟是5*60*1000毫秒
    //   this.step = 3; // 单位是秒
    //   this.getGpuWatchingData();

    //   // 定时刷新图表的数据
    //   clearInterval(this.gpuWatchTimer);
    //   this.gpuWatchTimer = null;
    //   this.gpuWatchTimer = setInterval(() => {
    //     // 调用训练的监控接口
    //     // 获取必要参数
    //     this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
    //     this.previousTime = (this.getCurrentTime() - 5 * 60 * 1000) / 1000; // 五分钟是5*60*1000毫秒
    //     this.step = 3; // 单位是秒
    //     this.getGpuWatchingData();
    //   }, 10000);
    // },

    // getTrainInfo() {
    //   TrainService.get(this.spaceId, this.trainId).then((res) => {
    //     this.train = res.data;
    //     res.data.container_resource_json ? this.trainConfig = res.data.container_resource_json : null;
    //     // 若当前训练未完成，就定时刷新训练状态，训练完成后显示训练结果
    //     clearInterval(this.statusTimer);
    //     this.statusTimer = null;
    //     this.statusTimer = setInterval(() => {
    //       this.getTrainInfo();
    //       this.hasResult = false;
    //     }, 10000);
    //     // if (this.train.running_status === 'RUNNING') {
    //     //   this.statusTimer = setInterval(() => {
    //     //     this.getTrainInfo();
    //     //     this.hasResult = false;
    //     //   }, 10000);
    //     // } else
    //     if (this.train.running_status === 'SUCCESS') {
    //       this.getFileList(res.data.downloads || []);
    //       clearInterval(this.statusTimer);
    //       this.statusTimer = null;
    //     }
    //   });
    // },
    // 时间线数据处理
    // timeLineProcess() {
    //   const time_line_list = this.timeLineOrigin;
    //   if (time_line_list) {
    //     time_line_list.forEach((item) => {
    //       if (item.event === 'failed') {
    //         item.event = 'run'; // eslint-disable-line
    //         item.status = 'fail'; // eslint-disable-line
    //       } else {
    //         item.status = 'success'; // eslint-disable-line
    //       }
    //       item.event = this.filterTimelineOperation(item.event); // eslint-disable-line
    //       item.content = `${item.user} ${item.event}了 ${item.train_name}训练`; // eslint-disable-line
    //     });
    //     this.timeLineData = time_line_list;
    //   }
    // },

    // 后端返回操作字段为英文，前端需要对照成中文
    // filterTimelineOperation(text) {
    //   let outputText = '';
    //   if (text === 'save') {
    //     outputText = '保存';
    //   } else if (text === 'run') {
    //     outputText = '运行';
    //   } else if (text === 'stop') {
    //     outputText = '停止';
    //   } else if (text === 'complete') {
    //     outputText = '完成';
    //   } else if (text === 'failed') {
    //     outputText = '失败';
    //   } else if (text === 'delete') {
    //     outputText = '删除';
    //   }
    //   return outputText;
    // },

    // 打开监控
    watchingInitail() {
      // 获取必要参数
      this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
      this.previousTime = (this.getCurrentTime() - 5 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
      this.step = 3; // 单位是秒
      this.getTrainWatchingData();
      // clearInterval(this.watchTimer);
      // this.watchTimer = null;
      // if (['RUNNING'].includes(this.train.running_status)) {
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
        if (['RUNNING'].includes(this.train.running_status)) {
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

    // 获取GPU卡的训练监控数据
    // getGpuWatchingData() {
    //   const newData = {
    //     start: this.previousTime,
    //     end: this.currentTime,
    //     step: this.step
    //   };

    //   TrainMonitorService.getGpuWatchingData(this.space.id, this.projectId, this.trainId, newData).then((res) => {
    //     this.gpuGroupData = [];
    //     const monitorGpu = res.monitor_gpu.result;
    //     const monitorGpuMemory = res.monitor_gpu_memory.result;
    //     monitorGpu.forEach((item, index) => {
    //       if (monitorGpuMemory[index].metric.pod_name === item.metric.pod_name) {
    //         if (!item.values) {
    //           // 无数据时
    //           const singleData1 = this.getEmptyData_twoline();
    //           const singleData2 = this.getEmptyData_twoline();
    //           const singleDataTotal = this.reformData_gpu_twoLine_second(singleData1, singleData2, 'GPU使用率', 'GPU显存');
    //           const removePort = String(item.metric.pod_name).split('-')[6];
    //           singleDataTotal.name = removePort;
    //           this.gpuGroupData.push(singleDataTotal);
    //         } else {
    //           // 有数据时
    //           const singleData1 = item.values;
    //           const singleData2 = monitorGpuMemory[index].values;
    //           const singleDataTotal = this.reformData_gpu_twoLine_second(singleData1, singleData2, 'GPU使用率', 'GPU显存');
    //           const removePort = String(item.metric.pod_name).split('-')[6];
    //           singleDataTotal.name = removePort;
    //           this.gpuGroupData.push(singleDataTotal);
    //         }
    //       }
    //     });
    //   });
    // },

    // 获取运行成功的训练的结果
    getFileList(downloads) {
      this.fileList = downloads || [];
      this.fileCount = downloads.length || 0;
      this.hasResult = true;
    },

    // 获取容器列表
    getLogList() {
      TrainService.getLogList(this.space.id, this.trainId).then((res) => {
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
      if (['RUNNING'].includes(this.train.running_status)) {
        this.getLogContent();
        this.refreshLog();
      } else if (['SUCCESS', 'FAILED'].includes(this.train.running_status)) {
        this.getLogContent();
      }
    },
    // 获取某个容器的服务日志
    getLogContent() {
      TrainService.getLogContent(this.space.id, this.trainId, this.selectedContainer.pod_name, this.selectedContainer.container_name).then((res) => {
        this.logContent = res.data.container_logs;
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
        ProjectService.stopTrains(this.space.id, this.trainId).then(() => {
          this.$message({
            showClose: true,
            message: '训练任务终止成功',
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
      this.$confirm(`是否确定删除训练任务${this.train.name}？`, '删除训练任务', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
        closeOnClickModal: false,
      }).then(() => {
        ProjectService.delete(this.space.id, this.trainId).then(() => {
          this.$message({
            showClose: true,
            message: '训练任务删除成功！',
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

    // 训练配置
    goToSetting() {
      this.$refs.workbenchDialog.show();
    },
    // 创建配置
    createSetting(info) {
      ProjectService.trainsSetting(this.space.id, this.trainId, info).then(() => {
        this.$message({
          showClose: true,
          message: '训练任务配置成功',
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
    // 取消排队
    cancelTrain() {
      ProjectService.cancelTrains(this.space.id, this.trainId).then(() => {
        this.$message({
          showClose: true,
          message: '训练任务取消排队成功',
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
