import { get } from 'vuex-pathify';

// mixins
import DataProcessMixin from '@/view/mixins/dataProcess';

// api
import OverviewMonitorService from '@/services/overview-monitor.service';
import ProjectService from '@/services/project.service';

export default {
  name: 'Homepage',

  mixins: [DataProcessMixin],

  data() {
    return {
      title: '集群概览',
      currentTime: '', // 当前时间的时间戳
      previousTime: '', // 第一期做当前时间提前一小时的时间
      step: '', // 步长（每过多少秒请求一次数据）
      timer: null,
      // all chart data
      gpuUsageNumbe: '0',
      runningJobCount: '0',
      totalJobCount: '0',
      nodeCount: '0',
      runningNodeCount: '0',
      totalNodeCount: '0',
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
    this.getTimeAndStep();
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
      // 第一排图表API
      this.getGpuActiveRatio();
      this.getTaskCount();
      this.getNodeCount();
      // this.getGpuUsedCount();
      this.getGpuTotalCount();

      // 第二排图表API
      this.getCpuUsedRatio();
      this.getMemoryInfo();
      this.getNetworkInfo();
      this.getDiskInfo();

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
      this.init(true);
    },

    // 获取当前时间的时间戳
    getCurrentTime() {
      return new Date().getTime();
    },

    // 获取节点数量
    getNodeCount() {
      OverviewMonitorService.getNodeCount(this.currentTime).then((res) => {
        if (res.status === 'success') {
          if (res.data.result.length === 0) {
            this.nodeCount = 0;
          } else {
            const curdata = res.data.result[0].value[1];
            this.nodeCount = curdata;
          }
        }
      });
    },

    // 获取正在运行任务数/任务总数
    getTaskCount() {
      ProjectService.getTaskCount(this.space.id).then((res) => {
        this.runningJobCount = res.running_task_num;
        this.totalJobCount = res.total_task_num;
      });
    },

    // 获取GPU活跃率
    getGpuActiveRatio() {
      OverviewMonitorService.getGpuActiveRatio(this.previousTime, this.currentTime, this.step).then((res) => {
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

    // 获取GPU使用数
    // getGpuUsedCount() {
    //   OverviewMonitorService.getGpuUsedCount(this.currentTime).then((res) => {
    //     if (res.status === 'success') {
    //       if (res.data.result.length === 0) {
    //         this.runningNodeCount = 0;
    //       } else {
    //         const curdata = res.data.result[0].value[1];
    //         this.runningNodeCount = curdata;
    //       }
    //     }
    //   });
    // },

    // 获取GPU使用数/GPU总数
    getGpuTotalCount() {
      ProjectService.getGpuUseTotalCount(this.currentTime).then((res) => {
        this.runningNodeCount = res.using_gpu_num;
        this.totalNodeCount = res.total_gpu_num;
      });
    },

    // 获取CPU使用率
    getCpuUsedRatio() {
      OverviewMonitorService.getCpuUsedRatio(this.previousTime, this.currentTime, this.step).then((res) => {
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

    // 获取内存的使用情况
    getMemoryInfo() {
      OverviewMonitorService.getUsedMemory(this.previousTime, this.currentTime, this.step).then((res) => {
        OverviewMonitorService.getFreeMemory(this.previousTime, this.currentTime, this.step).then((res1) => {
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

    // 获取网络情况(上传速率和下载速率),并清洗数据
    getNetworkInfo() {
      OverviewMonitorService.getNetworkDownload(this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line  
        OverviewMonitorService.getNetworkUpload(this.previousTime, this.currentTime, this.step).then((res1) => { // eslint-disable-line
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

    // 获取硬盘情况（读，写), 并清洗数据
    getDiskInfo() {
      OverviewMonitorService.getDiskRead(this.previousTime, this.currentTime, this.step).then((res) => {
        OverviewMonitorService.getDiskWrite(this.previousTime, this.currentTime, this.step).then((res1) => {
          if (res.status === 'success' && res.data.result.length) {
            const readData = res.data.result[0].values;
            const writeData = res1.data.result[0].values;
            const xdata = this.getMonitorNetworkData(readData)[0];
            const ydata = this.getMonitorNetworkData(readData)[1];
            const zdata = this.getMonitorNetworkData(writeData)[1];
            let legendData = [];
            const seriesData = [];
            // 设置图例（legend）的名字
            legendData = [
              {
                name: '读',
                icon: 'circle',
              },
              {
                name: '写',
                icon: 'circle',
              },
            ];
            seriesData[0] = {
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
            seriesData[1] = {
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
            this.diskXData = xdata;
            this.diskConfig.legend.data = legendData;
            this.diskConfig.series = seriesData;
          }
        });
      });
    },

    // 图表中线的颜色
    getTheColor(index) {
      if (index === 0) {
        return ["rgb(148, 189, 250)", "rgb(148, 189, 250, 0.3)"];
      }
      if (index === 1) {
        return ["rgb(144, 238, 144)", "rgb(144, 238, 144, 0.3)"];
      }
      if (index === 2) {
        return ["rgb(240, 230, 140)", "rgb(240, 230, 140, 0.3)"];
      }
      if (index === 3) {
        return ["rgb(153, 50, 204)", "rgb(153, 50, 204, 0.3)"];
      }
      if (index === 4) {
        return ["rgb(72, 209, 204)", "rgb(72, 209, 204, 0.3)"];
      }
      if (index === 5) {
        return ["rgb(244, 164, 96)", "rgb(244, 164, 96, 0.3)"];
      }
      if (index === 6) {
        return ["rgb(178, 34, 34)", "rgb(178, 34, 34, 0.3)"];
      }
      return ["rgb(219, 112, 147)", "rgb(219, 112, 147, 0.3)"];
    },


  },
};
