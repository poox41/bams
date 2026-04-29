import { get } from 'vuex-pathify';


// mixins
import DataProcessMixin from '@/view/mixins/dataProcess';
import { codemirror } from 'vue-codemirror';
import CreateWorkbench from '../dialogs/create-workbench.vue';
// api
import ServingService from '@/services/tf-serving.service';
import ServingMonitorService from '@/services/serving-moniter.service';
import 'codemirror/theme/base16-dark.css'; // eslint-disable-line

import "codemirror/mode/python/python.js"; // eslint-disable-line
import tools from '@/tools';

export default {
  name: 'ServingDetail',

  mixins: [DataProcessMixin],
  components: {
    codemirror,
    CreateWorkbench
  },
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
      doc: [],
      maxWidth: 880, // 图片最大宽度（即外层div宽度）
      maxHeight: 640,
      imgWidth: 0, // 图片的真实宽度
      imgHeight: 0,
      scale: 1, // 图片缩放比例（当图片大于最大宽度和高度时需要缩放）
      pointScaleX: 1, // 图标点缩放结果x
      pointScaleY: 1, // 图标点缩放结果y
      fileList: [],
      imageLoading: false, // 上传loading
      imageUrl: '', // 图像地址

      activeName: 'watching',
      servingId: '',
      servingInfo: '',
      detect_url: '', // 模型推理接口
      currentTime: '', // 当前时间的时间戳
      previousTime: '', // 第一期做当前时间提前一小时的时间
      step: 5, // 步长（每过多少秒请求一次数据）

      // 模型服务监控的变量
      servingCpu: [],
      servingGpu: [],
      servingGpuMemory: [],
      servingMemory: [],
      servingNetwork: [],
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
          tickCount: 5,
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
          tickCount: 5,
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
          tickCount: 5,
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
          tickCount: 5,
        },
      ],
      servingNetworkScale: [
        {
          dataKey: 'key',
          tickCount: 5,
        },
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val}`; }
        }
      ],
      servingAmountScale: [
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val}`; }
        },
        {
          dataKey: 'key',
          tickCount: 5,
        },
      ],
      servingTotalScale: [
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val}`; }
        },
        {
          dataKey: 'key',
          tickCount: 5,
        },
      ],
      selectedContainer: '',
      // 日志变量
      logContent: '',
      watchTimer: null,
      logTimer: null,
      statusTimer: null,
      timer: null,
      options: {
        mode: 'python',
        theme: 'base16-dark',
        readOnly: true,
        // 缩进格式
        tabSize: 2,
        value: ''
      },
      containerList: [],
      code: '',
      checkPods: {},
      statusList,
      editType: ''
    };
  },
  watch: {
    checkPods: {
      deep: true,
      immediate: false,
      async handler(newObj, old) {
        if (newObj.pod_name && newObj.pod_name !== old.pod_name) {
          if (this.activeName === 'watching') {
            clearInterval(this.logTimer);
             this.watchingInitail();
          } else if (this.activeName === 'log') {
            clearInterval(this.watchTimer);
            this.requestLogTimer();
          }
        }
        console.log(newObj, 11);
      },
    }
  },
  computed: {
    ...get('space/*'),
    statusName() {
      const list = this.statusList.find(item => item.code === this.servingInfo.status);
      return list ? list.name : '';
    },
    statusIcon() {
      const list = this.statusList.find(item => item.code === this.servingInfo.status);
      return list ? list.icon : '';
    },
    treeData() {
      if (!this.servingInfo.api_paths) return [];
      const health_detect = this.servingInfo.api_paths[0];
      const metadata = this.servingInfo.api_paths[1];
      const predict_service = this.servingInfo.api_paths[2];
      const data = [
        {
        label: '健康检查',
        value: health_detect.path,
        children: [{
          label: '请求方式',
          value: health_detect.method
        }, {
          label: '请求体',
          value: Object.keys(health_detect.request_body.data).length ? JSON.stringify(health_detect.request_body.data, null, 2) : ''
        }, {
          label: '响应',
          value: Object.keys(health_detect.response).length ? JSON.stringify(health_detect.response, null, 2) : ''
        }]
        }, {
          label: '模型元数据',
          value: metadata.path,
          children: [{
            label: '请求方式',
            value: metadata.method
          }, {
            label: '请求体',
            value: Object.keys(metadata.request_body.data).length ? JSON.stringify(metadata.request_body.data, null, 2) : ''
          }, {
            label: '响应',
            value: Object.keys(metadata.response).length ? JSON.stringify(metadata.response, null, 2) : ''
          }]
        }, {
          label: '模型推理',
          value: predict_service.path,
          children: [{
            label: '请求方式',
            value: predict_service.method
          }, {
            label: '请求体',
            value: Object.keys(predict_service.request_body.data).length ? JSON.stringify(predict_service.request_body.data, null, 2) : ''
          }, {
            label: '响应',
            value: Object.keys(predict_service.response).length ? JSON.stringify(predict_service.response, null, 2) : ''
          }]
        }
      ];
      return data;
    },
  },
  created() {

    this.servingId = this.$route.params.id;
    // this.dynamicsizes();
  },
  async mounted() {
    this.init();
  },

  destroyed() {
    clearInterval(this.watchTimer);
    clearInterval(this.logTimer);
    clearInterval(this.statusTimer);
    clearInterval(this.timer);
  },

  methods: {
    showCode(label) {
      return this.doc.includes(label);
    },
    async editCommand(command) {
      if (command === 'CANCEL') {
        await ServingService.cancel(this.space.id, this.servingId);
      } else if (command === 'STOP') {
        await ServingService.stop(this.space.id, this.servingId);
      } else if (command === 'WAITING') {
        await ServingService.restart(this.space.id, this.servingId);
      } else {
        await ServingService.delete(this.space.id, this.servingId);
        this.goBack();
        this.$message({
          showClose: true,
          message: '删除成功！',
          type: 'success'
        });
        return;
      }
      this.containerList = [];
      this.selectedContainer = '';
      this.checkPods = {};
      this.getServingDetail();
      this.$message({
        showClose: true,
        message: '更新成功！',
        type: 'success'
      });
    },
    async getPods() {
      if (this.selectedContainer) return;
      const data = await ServingService.getPods(this.space.id, this.servingId);
      this.containerList = data.data || [];
      this.selectedContainer = this.containerList[0] ? this.containerList[0].container_name : '';
      this.checkPods = this.containerList[0] || {};
      console.log(this.servingInfo.status, 99);
    },
    async init() {

      await this.getServingDetail();
      // await this.getPods();
    },
    // 设置页面tab
    setPageMenu(tab) {
      if (tab.name === 'watching') {
        clearInterval(this.logTimer);
        this.watchingInitail();
      } else if (tab.name === 'log') {

        clearInterval(this.watchTimer);
        this.requestLogTimer();
      } else {
        clearInterval(this.logTimer);
        clearInterval(this.watchTimer);
        this.$nextTick(() => {
          this.code = this.servingInfo.template_code;
        });
      }

    },
    // 获取当前服务状态
    getServingStatus(status) {
      return this.servingInfo.status === status;
    },
    openWorkbenchConfig() {
      this.editType = 'create';
      this.$refs.workbenchDialog.show();
    },
    // 关闭配置工作台弹层
    closeWorkbenchConfig() {
      this.resourceData = {};
    },
    // 配置工作台
    createWorkbenchConfig(data) {
      const newData = {
        container_resource_json: {
          cpu: data.cpu,
          gpu: data.gpu,
          memory: data.memory,
        },
      };
      ServingService.createWorkbench(this.space.id, this.servingId, newData).then(async(res) => {
        if (res) {
          this.getServingDetail();
        }
      });
    },
    // 获取当前时间的时间戳
    getCurrentTime() {
      return new Date().getTime();
    },

    // 初始化监控，监控定时器
    watchingInitail() {
      // 获取必要参数
      this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
      this.previousTime = (this.getCurrentTime() - 60 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
      this.step = 5; // 单位是秒
      this.getServingWatchingData();
      this.watchTimer = setInterval(() => {
        // 调用训练的监控接口
        // 获取必要参数
        this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
        this.previousTime = (this.getCurrentTime() - 60 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
        this.step = 5; // 单位是秒
        if (this.servingInfo.status === 'RUNNING') {
          this.getServingWatchingData();
        }
      }, 10000);
    },

    // 获取监控数据
    getServingWatchingData() {
      const data = {
        start: this.previousTime,
        end: this.currentTime,
        step: this.step
      };
      if (!this.checkPods.pod_name) return;
      console.log(this.servingInfo.status, 23883);
      if (!['RUNNING', 'SUCCESS', 'FAILED', 'PENDING'].includes(this.servingInfo.status)) return;
      ServingMonitorService.getServingMonitor(this.space.id, this.checkPods.pod_name, this.checkPods.container_name, data).then((res) => {
        if (res.monitor_cpu.result.length) {
          const cpuData = res.monitor_cpu.result[0].values;
          this.servingCpu = this.reformData_line_second(cpuData);
        } else {
          this.servingCpu = this.getEmptyData();
        }
        if (res.monitor_gpu.result.length) {
          const gpuData = res.monitor_gpu.result[0].values;
          this.servingGpu = this.reformData_line_second(gpuData);
        } else {
          this.servingGpu = this.getEmptyData();
        }
        if (res.monitor_memory.result.length) {
          const memoryData = res.monitor_memory.result[0].values;
          this.servingMemory = this.reformData_line_second(memoryData);
        } else {
          this.servingMemory = this.getEmptyData();
        }
        if (res.monitor_gpu_memory.result.length) {
          const gpuMemoryData = res.monitor_gpu_memory.result[0].values;
          this.servingGpuMemory = this.reformData_line_second(gpuMemoryData);
        } else {
          this.servingGpuMemory = this.getEmptyData();
        }
        if (res.monitor_network_in.result.length && res.monitor_network_out.result.length) {
          const downloadData = res.monitor_network_in.result[0].values;
          const uploadData = res.monitor_network_out.result[0].values;
          this.servingNetwork = this.reformData_twoLine_second(uploadData, downloadData, '下载速率', '上传速率');
        } else {
          const downloadData = this.getEmptyData_twoline();
          const uploadData = this.getEmptyData_twoline();
          this.servingNetwork = this.reformData_twoLine_second(uploadData, downloadData, '下载速率', '上传速率');
        }
        // if (res.monitor_qps.result.length) {
        //   const workerCountData = res.monitor_qps.result[0].values;
        //   this.servingRequestAmount = this.reformData_line_second(workerCountData);
        // } else {
        //   this.servingRequestAmount = this.getEmptyData();
        // }
        // if (res.monitor_request_total.result.length) {
        //   const requestTotalCountData = res.monitor_request_total.result[0].values;
        //   this.servingRequestTotal = this.reformData_line_second(requestTotalCountData);
        // } else {
        //   this.servingRequestTotal = this.getEmptyData();
        // }
      });
    },

    // 获取服务详情
    getServingDetail() {
      const localNetPath = tools.utils.getLocalNetPath();
      const originUrl = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin // eslint-disable-line
      return new Promise((resolve) => {
        ServingService.getServingDetail(this.space.id, this.servingId).then((res) => {
          this.servingInfo = res.data;
          this.servingInfo.serving_url = `${originUrl}${res.api_url}`;
          this.detect_url = res.detect_url;
          clearInterval(this.timer);
          this.WorkbenchStatus(res.data.status);
          resolve();
        });
      });

    },
    // 工作台启动中提示信息
    async WorkbenchStatus(status) {
      if (status === 'PENDING' || status === 'RUNNING' || status === 'SUCCESS' || status === 'FAILED') {
        await this.getPods();
      }
      if (status === 'WAITING' || status === 'CREATING' || status === 'PENDING' || status === 'RUNNING') {
        this.timer = setInterval(() => {
          this.getServingDetail();
        }, 3000);
      }
    },

    // 定时请求服务日志
    requestLogTimer() {
      this.getLog();
      this.logTimer = setInterval(() => {
        if (this.servingInfo.status === 'RUNNING') {
          this.getLog();
        }
      }, 5000);
    },

    // 获取服务日志
    getLog() {
      if (!this.checkPods.pod_name) return;
      if (!['RUNNING', 'SUCCESS', 'FAILED', 'PENDING'].includes(this.servingInfo.status)) return;
      ServingService.getServingLog(this.space.id, this.servingId, this.checkPods.pod_name, this.checkPods.container_name).then((res) => {
        this.logContent = res.data.log;
        this.logScrollBottom();
      });
    },

    // 日志滚动到最底部
    logScrollBottom() {
      const logEl = this.$refs.log;
      logEl.scrollTop = logEl.scrollHeight;
    },
    // changeSelection(v) {
    //   // this.logContent = this.selectedContainer.container_logs;
    //   const target = this.containerList.find(item => item.container_name === v);
    //   // this.logContent = target.container_logs;
    //   this.checkPods = target;
    //   this.getLog();
    // },
    // 返回列表页
    goBack() {
      this.$router.go(-1);
    },
  },
  filters: {
    serverType(v) {
      if (!v) return '-';
      return v === 'local' ? '本地部署' : '镜像打包';
    }
  }
};
