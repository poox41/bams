import { get } from 'vuex-pathify';

// mixins
import DataProcessMixin from '@/view/mixins/dataProcess';

// api
import NodeMonitorService from '@/services/node-monitor.service';
import ProjectService from '@/services/project.service';

export default {
  name: 'NodeOverview',

  mixins: [DataProcessMixin],

  data() {
    return {
      title: '节点监控',
      currentTime: '', // 当前时间的时间戳
      previousTime: '', // 第一期做当前时间提前一小时的时间
      step: '', // 步长,单位为秒
      nodeList: [],
      selectedNode: '',
      timer: null,
      // all chart data
      gpuUsageNumbe: '0',
      runningJobCount: '0',
      totalJobCount: '0',
      nodeCount: '',
      runningNodeCount: '',
      totalNodeCount: '',
      // echart style
      userStyle: {
        style: {
          height: '290px',
        },
        scale: '0.5',
      },
      // cpu使用率
      cpuUsedXData: [],
      cpuUsedConfig: {
        series: [],
        unit: ' %',
        yMin: 0,
        yMax: 100,
      },
      // 内存
      memoryXData: [],
      memoryConfig: {
        legend: {
          data: [],
          top: '20',
        },
        series: [],
        unit: ' GiB',
        yMin: 0,
      },
      // 网络
      networkXData: [],
      networkConfig: {
        legend: {
          data: [],
          top: '20',
        },
        series: [],
        unit: ' Mbps',
        yMin: 0,
      },
      // 硬盘
      diskXData: [],
      diskConfig: {
        legend: {
          data: [],
          top: '20',
        },
        series: [],
        unit: ' Mbps',
        yMin: 0,
      },
    };
  },

  mounted() {
    this.init();
  },

  beforeDestroy() {
    clearInterval(this.timer);
  },

  computed: {
    ...get('space/*'),
    ...get('auth/*'),
  },

  methods: {
    // 初始化
    init() {
      this.getTimeAndStep();
      this.getNodeList();
    },

    // 获取当前时间的时间戳
    getCurrentTime() {
      return new Date().getTime();
    },

    // 获取当前时间，过去时间的时间戳和请求步长
    getTimeAndStep() {
      this.currentTime = this.getCurrentTime() / 1000; // 时间戳需要以秒为单位去请求普罗米修斯的接口
      this.previousTime = (this.getCurrentTime() - 60 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
      this.step = 60; // 单位是秒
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
          // 获取node节点监控数据
          this.getNodeData(true);
        }
      });
    },

    // 用户选择node节点后，调用所有node节点的API集合
    getNodeData(isFirstTime) {
      // 获取当前时间，过去时间的时间戳和请求步长
      this.getTimeAndStep();

      // 第一排chart
      this.getNodeGpuActiveRatio();
      this.getTaskCount();
      this.getNodeGpuUsedCount();
      this.getNodeGpuTotalCount();

      // 第二排chart
      this.getNodeCpuUsedRatio();
      this.getNodeMemoryInfo();
      this.getNodeNetworkInfo();
      this.getNodeDiskInfo();

      if (isFirstTime) {
        // 定时刷新图表
        this.timer = setInterval(() => {
          this.getNodeData(false);
        }, 10000);
      }
    },

    // 节点切换
    changeSelection(name) {
      // 清除node监控的计时器
      clearInterval(this.timer);
      this.selectedNode = name;
      this.getNodeData(true);
    },

    // 获取正在运行任务数/任务总数
    getTaskCount() {
      ProjectService.getTaskCount(this.space.id).then((res) => {
        this.runningJobCount = res.running_task_num;
        this.totalJobCount = res.total_task_num;
      });
    },

    // 获取node的GPU活跃率
    getNodeGpuActiveRatio() {
      const node = this.selectedNode.split(':')[0];
      NodeMonitorService.getNodeGpuActiveRatio(node, this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            this.gpuUsageNumbe = '0';
          } else {
            const l = res.data.result[0].values.length || 0;
            const curdata = res.data.result[0].values[l - 1][1];
            this.gpuUsageNumbe = Math.round(curdata * 100) / 100;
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
            const curData = res.data.result[0].value[1];
            this.runningNodeCount = curData;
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
            const curData = res.data.result[0].value[1];
            this.totalNodeCount = curData;
          }
        }
      });
    },

    // 获取node的CPU使用率
    getNodeCpuUsedRatio() { // eslint-disable-next-line
      NodeMonitorService.getNodeCpuUsedRatio(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const cpuData = res.data.result[0].values;
          const xdata = this.getMonitorRatioData(cpuData)[0];
          const ydata = this.getMonitorRatioData(cpuData)[1];
          const seriesData = [];
          seriesData.push({
            // 设置图例（legend）的名字
            name: 'CPU使用率',
            // 设置y轴数据
            data: ydata,
            type: 'line',
            symbol: "none",
            color: 'rgb(148, 189, 250)',
            areaStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [{
                  offset: 0, color: 'rgb(148, 189, 250, 0.3)' // 0% 处的颜色
                }, {
                  offset: 0.8, color: '#fff' // 60% 处的颜色
                }],
                global: false // 缺省为 false
              }
            },
          });
          this.cpuUsedXData = xdata;
          this.cpuUsedConfig.series = seriesData;
        }
      });
    },

    // 获取node的内存的使用情况
    getNodeMemoryInfo() { // eslint-disable-next-line
      NodeMonitorService.getNodeUsedMemory(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => {
        NodeMonitorService.getNodeFreeMemory(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res1) => { // eslint-disable-line
          if (res.status === 'success' && res.data.result.length) {
            const usedMemory = res.data.result[0].values;
            const freeMemory = res1.data.result[0].values;
            const xdata = this.getMonitorMemoryData(usedMemory)[0];
            const ydata = this.getMonitorMemoryData(usedMemory)[1];
            const zdata = this.getMonitorMemoryData(freeMemory)[1];
            this.memoryXData = xdata;
            // 设置图例（legend）的名字
            this.memoryConfig.legend = {
              data: [
                {
                  name: '已使用内存',
                  icon: 'circle',
                },
                {
                  name: '空闲内存',
                  icon: 'circle',
                },
              ],
              top: '20',
            };
            this.memoryConfig.series[0] = {
              // 设置图例（legend）的名字
              name: '已使用内存',
              // 设置y轴数据
              data: ydata,
              type: 'line',
              symbol: "none",
              color: 'rgb(148, 189, 250)',
              areaStyle: {
                color: {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 0,
                  y2: 1,
                  colorStops: [{
                    offset: 0, color: 'rgb(148, 189, 250, 0.3)' // 0% 处的颜色
                  }, {
                    offset: 0.8, color: '#fff' // 60% 处的颜色
                  }],
                  global: false // 缺省为 false
                }
              },
            };
            this.memoryConfig.series[1] = {
              // 设置图例（legend）的名字
              name: '空闲内存',
              // 设置y轴数据
              data: zdata,
              type: 'line',
              symbol: "none",
              color: 'rgb(34, 195, 106)',
              areaStyle: {
                color: {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 0,
                  y2: 1,
                  colorStops: [{
                    offset: 0, color: 'rgb(34, 195, 106, 0.3)' // 0% 处的颜色
                  }, {
                    offset: 0.8, color: '#fff' // 60% 处的颜色
                  }],
                  global: false // 缺省为 false
                }
              },
            };
          } else {
            this.memoryXData = this.getXaxisEmptyData();
          }
        });
      });
    },

    // 获取node的网络情况(上传速率和下载速率),并清洗数据
    getNodeNetworkInfo() {
      NodeMonitorService.getNodeNetworkDownload(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        NodeMonitorService.getNodeNetworkUpload(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res1) => { // eslint-disable-line
          if (res.status === 'success' && res.data.result.length) {
            const downloadData = res.data.result[0].values;
            const uploadData = res1.data.result[0].values;
            const xdata = this.getMonitorNetworkData(downloadData)[0];
            const ydata = this.getMonitorNetworkData(downloadData)[1];
            const zdata = this.getMonitorNetworkData(uploadData)[1];
            this.networkXData = xdata;
            // 设置图例（legend）的名字
            this.networkConfig.legend = {
              data: [
                {
                  name: '下载速率',
                  icon: 'circle',
                },
                {
                  name: '上传速率',
                  icon: 'circle',
                },
              ],
              top: '20',
            };
            this.networkConfig.series[0] = {
              // 设置图例（legend）的名字
              name: '下载速率',
              // 设置y轴数据
              data: ydata,
              type: 'line',
              symbol: "none",
              color: 'rgb(148, 189, 250)',
              areaStyle: {
                color: {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 0,
                  y2: 1,
                  colorStops: [{
                    offset: 0, color: 'rgb(148, 189, 250, 0.3)' // 0% 处的颜色
                  }, {
                    offset: 0.8, color: '#fff' // 60% 处的颜色
                  }],
                  global: false // 缺省为 false
                }
              },
            };
            this.networkConfig.series[1] = {
              // 设置图例（legend）的名字
              name: '上传速率',
              // 设置y轴数据
              data: zdata,
              type: 'line',
              symbol: "none",
              color: 'rgb(34, 195, 106)',
              areaStyle: {
                color: {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 0,
                  y2: 1,
                  colorStops: [{
                    offset: 0, color: 'rgb(34, 195, 106, 0.3)' // 0% 处的颜色
                  }, {
                    offset: 0.8, color: '#fff' // 60% 处的颜色
                  }],
                  global: false // 缺省为 false
                }
              },
            };
          }
        });
      });
    },

    // 获取node的硬盘情况（读，写), 并清洗数据
    getNodeDiskInfo() {
      NodeMonitorService.getNodeDiskRead(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        NodeMonitorService.getNodeDiskWrite(this.selectedNode, this.previousTime, this.currentTime, this.step).then((res1) => { // eslint-disable-line
          if (res.status === 'success' && res.data.result.length) {
            const readData = res.data.result[0].values;
            const writeData = res1.data.result[0].values;
            const xdata = this.getMonitorNetworkData(readData)[0];
            const ydata = this.getMonitorNetworkData(readData)[1];
            const zdata = this.getMonitorNetworkData(writeData)[1];
            this.diskXData = xdata;
            // 设置图例（legend）的名字
            this.diskConfig.legend = {
              data: [
                {
                  name: '读',
                  icon: 'circle',
                },
                {
                  name: '写',
                  icon: 'circle',
                },
              ],
              top: '20',
            };
            this.diskConfig.series[0] = {
              // 设置图例（legend）的名字
              name: '读',
              // 设置y轴数据
              data: ydata,
              type: 'line',
              symbol: "none",
              color: 'rgb(148, 189, 250)',
              areaStyle: {
                color: {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 0,
                  y2: 1,
                  colorStops: [{
                    offset: 0, color: 'rgb(148, 189, 250, 0.3)' // 0% 处的颜色
                  }, {
                    offset: 0.8, color: '#fff' // 60% 处的颜色
                  }],
                  global: false // 缺省为 false
                }
              },
            };
            this.diskConfig.series[1] = {
              // 设置图例（legend）的名字
              name: '写',
              // 设置y轴数据
              data: zdata,
              type: 'line',
              symbol: "none",
              color: 'rgb(34, 195, 106)',
              areaStyle: {
                color: {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 0,
                  y2: 1,
                  colorStops: [{
                    offset: 0, color: 'rgb(34, 195, 106, 0.3)' // 0% 处的颜色
                  }, {
                    offset: 0.8, color: '#fff' // 60% 处的颜色
                  }],
                  global: false // 缺省为 false
                }
              },
            };
          }
        });
      });
    },

  },
};
