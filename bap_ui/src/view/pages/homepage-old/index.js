import { get } from 'vuex-pathify';

// mixins
import DataProcessMixin from '@/view/mixins/dataProcess';

// api
import OverviewMonitorService from '@/services/overview-monitor.service';
import NodeMonitorService from '@/services/node-monitor.service';
import PodMonitorService from '@/services/pod-monitor.service';
import ProjectService from '@/services/project.service';

export default {
  name: 'NodeOverview',

  mixins: [DataProcessMixin],

  data() {
    return {
      title: '集群概览',
      currentTime: '', // 当前时间的时间戳
      previousTime: '', // 第一期做当前时间提前一小时的时间
      step: '', // 步长（每过多少秒请求一次数据）
      projectCount: '',
      datasetCount: '',
      algorithmCount: '',
      nodeList: [],
      selectedNode: '',
      // all chart data
      gpuUsageData: [
        { value: 50 },
      ],
      runningJobCount: '0',
      totalJobCount: '0',
      nodeCount: '',
      runningNodeCount: '',
      totalNodeCount: '',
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
          tickCount: 5,
        },
      ],
      memoryData: [],
      memoryScale: [
        {
          dataKey: 'key',
          min: 0,
          max: 1,
          tickCount: 5,
        },
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val} `; }
        }
      ],
      networkData: [],
      networkScale: [
        {
          dataKey: 'key',
          min: 0,
          max: 1,
          tickCount: 5,
        },
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val} `; }
        }
      ],
      diskData: [],
      diskScale: [
        {
          dataKey: 'key',
          min: 0,
          max: 1,
          tickCount: 5,
        },
        {
          dataKey: 'value',
          formatter: function formatter(val) { return `${val} `; }
        }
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
          tickCount: 5,
        },
      ],
      gpuMemoryUsedData: [],
      gpuMemoryUsedScale: [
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
      // gpuPowerUsedData: [],
      // gpuPowerUsedScale: [
      //   {
      //     dataKey: 'value',
      //     formatter: function formatter(val) { return `${val}W`; }
      //   },
      //   {
      //     dataKey: 'key',
      //     tickCount: 5,
      //   },
      // ],
      gpuUsedTwoData: [],
      gpuUsedTwoScale: [
        {
          dataKey: 'key',
          tickCount: 5,
        },
        {
          dataKey: 'value',
          min: 0,
          max: 100,
          formatter: function formatter(val) { return `${val} %`; }
        }
      ],
      podUsedData: [],
      podGpuUsedData: [],
      podGpuMemoryUsedData: [],
      podGpuCountData: [],
      isNode: true,
    };
  },

  mounted() {
    this.init(true);
  },

  beforeDestroy() {
    clearInterval(this.timer);
  },

  computed: {
    ...get('space/*'),
    ...get('auth/*'),
  },

  methods: {
    init(isFirstTime) {
      // 获取当前时间，过去时间的时间戳和请求步长
      this.getTimeAndStep();

      // 获取所有node的列表
      this.nodeList = [];
      this.getNodeList();

      // 第一排图表API
      this.getGpuActiveRatio();
      this.getTaskCount();
      this.getNodeCount();
      this.getGpuUsedCount();
      this.getGpuTotalCount();

      // 第二排图表API
      this.getCpuUsedRatio();
      this.getMemoryInfo();
      this.getNetworkInfo();

      // 第三排图表API
      this.getDiskInfo();
      this.getGpuUsedRatio();
      this.getGpuMemoryUsedRatio();
      // this.getGpuPowerUsed();

      if (isFirstTime) {
        // 定时刷新图表
        this.timer = setInterval(() => {
          this.init(false);
        }, 10000);
      }
    },

    // 获取当前时间，过去时间的时间戳和请求步长
    getTimeAndStep() {
      this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
      this.previousTime = (this.getCurrentTime() - 60 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
      this.step = 60; // 单位是秒
    },


    // 获取当前时间的时间戳
    getCurrentTime() {
      return new Date().getTime();
    },

    // 获取所有node节点列表
    getNodeList() {
      NodeMonitorService.getNodeInfo(this.currentTime).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const data = res.data.result;
          data.forEach((item) => {
            this.nodeList.push({ name: item.metric.instance });
          });
          this.selectedNode = this.nodeList[0].name;
        }
      });
    },

    // 获取GPU活跃率
    getGpuActiveRatio() {
      OverviewMonitorService.getGpuActiveRatio(this.currentTime).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            const data = [{ value: 0 }];
            this.gpuUsageData = data;
          } else {
            const usage = res.data.result[0].value[1];
            const data = [{ value: usage }];
            this.gpuUsageData = data;
          }
        }
      });
    },

    // 获取节点数量
    getNodeCount() {
      OverviewMonitorService.getNodeCount(this.currentTime).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            this.nodeCount = 0;
          } else {
            const nodeCount = res.data.result[0].value[1];
            this.nodeCount = nodeCount;
          }
        }
      });
    },

    // 获取GPU使用数
    getGpuUsedCount() {
      OverviewMonitorService.getGpuUsedCount(this.currentTime).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            this.runningNodeCount = 0;
          } else {
            const runningNodeCount = res.data.result[0].value[1];
            this.runningNodeCount = runningNodeCount;
          }
        }
      });
    },

    // 获取GPU总数
    getGpuTotalCount() {
      OverviewMonitorService.getGpuTotalCount(this.currentTime).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            this.totalNodeCount = 0;
          } else {
            const totalNodeCount = res.data.result[0].value[1];
            this.totalNodeCount = totalNodeCount;
          }
        }
      });
    },

    // 获取CPU使用率
    getCpuUsedRatio() {
      OverviewMonitorService.getCpuUsedRatio(this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const data = res.data.result[0].values;
          this.cpuData = this.reformData_line(data);
        }
      });
    },

    // 获取内存的使用情况
    getMemoryInfo() {
      OverviewMonitorService.getUsedMemory(this.previousTime, this.currentTime, this.step).then((res) => {
        let usedMemoryData = [];
        if (res.status === 'success' && res.data.result.length) {
          usedMemoryData = res.data.result[0].values;
          OverviewMonitorService.getFreeMemory(this.previousTime, this.currentTime, this.step).then((res1) => { // eslint-disable-line
            const freeMemoryData = res1.data.result[0].values;

            OverviewMonitorService.getCacheMemory(this.previousTime, this.currentTime, this.step).then((res2) => { // eslint-disable-line
              const cacheMemoryData = res2.data.result[0].values; // eslint-disable-next-line
              this.memoryData = this.reformData_threeLine(usedMemoryData, freeMemoryData, cacheMemoryData, '已使用内存', '空闲内存', '缓存');
            });
          });
        }
      });
    },

    // 获取网络情况(上传速率和下载速率),并清洗数据
    getNetworkInfo() {
      OverviewMonitorService.getNetworkDownload(this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        let downloadData = [];
        if (res.status === 'success' && res.data.result.length) {
          downloadData = res.data.result[0].values;
          OverviewMonitorService.getNetworkUpload(this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
            const uploadData = res.data.result[0].values;
            this.networkData = this.reformData_twoLine(uploadData, downloadData, '下载速率', '上传速率');
          });
        }
      });
    },

    // 获取硬盘情况（读，写), 并清洗数据
    getDiskInfo() {
      OverviewMonitorService.getDiskRead(this.previousTime, this.currentTime, this.step).then((res) => {
        let readData = [];
        if (res.status === 'success' && res.data.result.length) {
          readData = res.data.result[0].values;

          OverviewMonitorService.getDiskWrite(this.previousTime, this.currentTime, this.step).then((res1) => {
            const writeData = res1.data.result[0].values;
            this.diskData = this.reformData_twoLine(writeData, readData, '读', '写');
          });
        }
      });
    },

    // 获取所有GPU的平均使用率
    getGpuUsedRatio() {
      OverviewMonitorService.getGpuUsedRatio(this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const readData = res.data.result[0].values;
          this.gpuUsedData = this.reformData_line(readData);
        }
      });
    },

    // 获取所有GPU内存的平均使用率
    getGpuMemoryUsedRatio() {
      OverviewMonitorService.getGpuMemoryUsedRatio(this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const readData = res.data.result[0].values;
          this.gpuMemoryUsedData = this.reformData_line(readData);
        }
      });
    },

    // 获取所有GPU的平均能耗
    // getGpuPowerUsed() {
    //   OverviewMonitorService.getGpuPowerUsed(this.previousTime, this.currentTime, this.step).then((res) => {
    //     if (res.status === 'success' && res.data.data.result.length) {
    //       const readData = res.data.data.result[0].values;
    //       this.gpuPowerUsedData = this.reformData_line(readData);
    //     }
    //   });
    // },

    // 用户选择node节点后，调用所有node节点的API集合
    changeToNodeLevel(isFirstTime) {
      // 获取当前时间，过去时间的时间戳和请求步长
      this.getTimeAndStep();

      // 获取所有node的列表
      this.nodeList = [];
      this.getNodeList();

      // 第一排chart
      this.getNodeGpuActiveRatio();
      this.getTaskCount(); // 正在运行任务数/任务总数并不会因为选择“概览”还是具体的node而改变
      this.getNodeCount(); // 节点数量并不会因为选择“概览”还是具体的node而改变
      this.getNodeGpuUsedCount();
      this.getNodeGpuTotalCount();

      // 第二排chart
      this.getNodeCpuUsedRatio();
      this.getNodeMemoryInfo();
      this.getNodeNetworkInfo();

      // 第三排chart
      this.getNodeDiskInfo();
      this.getNodeGpuUsedRatio();
      // this.getNodeGpuMemoryUsedRatio();

      if (isFirstTime) {
        // 定时刷新图表
        this.timer = setInterval(() => {
          this.changeToNodeLevel(false);
        }, 10000);
      }
    },


    changeSelection(name) {
      // 清除node监控的计时器
      clearInterval(this.timer);
      this.selectedNode = name;
      this.changeToNodeLevel(true);
    },

    // 以下接口为node level的监控接口

    // 获取node的GPUpod数量
    getNodeGpuPodCount() {
      PodMonitorService.getNodeGpuPodCount(this.space.id, this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.result.length) {
        this.podGpuCountData = res.result;
        this.podUsedData = this.reformData_doubleY(this.podGpuUsedData, this.podGpuCountData, this.podGpuMemoryUsedData);
        }
      });
    },
    // 获取node的GPU活跃率
    getNodeGpuActiveRatio() {
      NodeMonitorService.getNodeGpuActiveRatio(this.selectedNode, this.currentTime).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            const data = [{ value: 0 }];
            this.gpuUsageData = data;
          } else {
            const usage = res.data.result[0].value[1];
            const data = [{ value: usage }];
            this.gpuUsageData = data;
          }
        }
      });
    },

    // 获取node的GPU使用数
    getNodeGpuUsedCount() {
      NodeMonitorService.getNodeGpuUsedCount(this.selectedNode, this.currentTime).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            this.runningNodeCount = 0;
          } else {
            const runningNodeCount = res.data.result[0].value[1];
            this.runningNodeCount = runningNodeCount;
          }
        }
      });
    },

    // 获取node的GPU总数
    getNodeGpuTotalCount() {
      NodeMonitorService.getNodeGpuTotalCount(this.selectedNode, this.currentTime).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            this.totalNodeCount = 0;
          } else {
            const totalNodeCount = res.data.result[0].value[1];
            this.totalNodeCount = totalNodeCount;
          }
        }
      });
    },

    // 获取node的CPU使用率
    getNodeCpuUsedRatio() { // eslint-disable-next-line
      NodeMonitorService.getNodeCpuUsedRatio(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const data = res.data.result[0].values;
          this.cpuData = this.reformData_line(data);
        }
      });
    },

    // 获取node的内存的使用情况
    getNodeMemoryInfo() { // eslint-disable-next-line
      NodeMonitorService.getNodeUsedMemory(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const usedMemoryData = res.data.result[0].values;

          NodeMonitorService.getNodeFreeMemory(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res1) => { // eslint-disable-line
            const freeMemoryData = res1.data.result[0].values;

            NodeMonitorService.getNodeCacheMemory(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res2) => { // eslint-disable-line
              const cacheMemoryData = res2.data.result[0].values; // eslint-disable-next-line
              this.memoryData = this.reformData_threeLine(usedMemoryData, freeMemoryData, cacheMemoryData, '已使用内存', '空闲内存', '缓存');
            });
          });
        }
      });
    },

    // 获取node的网络情况(上传速率和下载速率),并清洗数据
    getNodeNetworkInfo() {
      NodeMonitorService.getNodeNetworkDownload(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        if (res.status === 'success' && res.data.result.length) {
          const downloadData = res.data.result[0].values;

          NodeMonitorService.getNodeNetworkUpload(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
            const uploadData = res.data.result[0].values;
            this.networkData = this.reformData_twoLine(uploadData, downloadData, '下载速率', '上传速率');
          });
        }
      });
    },

    // 获取node的硬盘情况（读，写), 并清洗数据
    getNodeDiskInfo() {
      NodeMonitorService.getNodeDiskRead(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        if (res.status === 'success' && res.data.result.length) {
          const readData = res.data.result[0].values;

          NodeMonitorService.getNodeDiskWrite(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res1) => { // eslint-disable-line
            const writeData = res1.data.result[0].values;
            this.diskData = this.reformData_twoLine(writeData, readData, '读', '写');
          });
        }
      });
    },

    // 获取指定node的所有GPU的平均使用率
    getNodeGpuUsedRatio() {
      NodeMonitorService.getNodeGpuUsedRatio(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        if (res.status === 'success' && res.data.result.length) {
          this.podGpuUsedData = res.data.result;
          this.getNodeGpuMemoryUsedRatio();
        }
      });
    },

    // 获取node的GPU内存使用率
    getNodeGpuMemoryUsedRatio() {
      NodeMonitorService.getNodeGpuMemoryUsedRatio(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          this.podGpuMemoryUsedData = res.data.result;
          // 若用户选择节点监控，展示GPU卡的内存使用率和pod数(双Y轴图表)
          // 因为gpu-share方案废弃
          // this.getNodeGpuPodCount();
          // 此业务逻辑废弃
          // console.log(this.totalNodeCount && this.selectedNode !== '集群概览');
          const gpuRatioList = this.podGpuUsedData;
          if (gpuRatioList.length > 1) {
            this.gpuUsedTwoData = [];
            gpuRatioList.forEach((element, index) => {
              const arr = this.reformData_twoLine(element.values, this.podGpuMemoryUsedData[index].values, 'GPU使用率', 'GPU显存');
              this.gpuUsedTwoData.push(arr);
            });
          } else {
            const paramA = this.podGpuUsedData[0].values;
            const paramB = this.podGpuMemoryUsedData[0].values;
            this.gpuUsedTwoData[0] = this.reformData_twoLine(paramA, paramB, 'GPU使用率', 'GPU显存');
          }
        //  console.log(this.gpuUsedTwoData);
        }
      });
    },

    // 获取指定node的所有GPU的平均能耗
    // getNodeGpuPowerUsed() {
    //   NodeMonitorService.getNodeGpuPowerUsed(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
    //     if (res.status === 'success' && res.data.data.result.length) {
    //       const readData = res.data.data.result[0].values;
    //       this.gpuPowerUsedData = this.reformData_line(readData);
    //     }
    //   });
    // },


    // 获取正在运行任务数/任务总数
    getTaskCount() {
      ProjectService.getTaskCount(this.space.id).then((res) => {
        this.runningJobCount = res.running_task_num;
        this.totalJobCount = res.total_task_num;
      });
    }
  },
};
