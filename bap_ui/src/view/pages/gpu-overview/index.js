import { get } from 'vuex-pathify';

// mixins
import DataProcessMixin from '@/view/mixins/dataProcess';
import { DURATIONS, REFRESHTIMES } from '@/config/monitorConfig';

// api
import GpuMonitorService from '@/services/gpu-monitor.service';

export default {
  name: 'GpuOverview',

  mixins: [DataProcessMixin],

  data() {
    return {
      currentTime: '', // 当前时间的时间戳
      previousTime: '', // 第一期做当前时间提前一小时的时间
      step: 60, // 步长,单位为秒
      range: 1, // 监控时间范围，单位为小时
      durations: [], // 显示范围表
      refreshtimes: [], // 刷新选项表
      nodeList: [],
      nodeListAll: [], //  所有节点数据
      selectedNode: '',
      gpuList: [],
      selectedGpu: 'All',
      // echart style
      userStyle: {
        style: {
          height: '290px',
        },
        scale: '0.5',
      },
      // gpu使用率
      gpuUsedXData: [],
      gpuUsedConfig: {
        legend: {
          data: [],
          top: '20',
        },
        series: [],
        unit: ' %',
        yMin: 0,
        yMax: 100,
      },
      // gpu显存使用率
      memoryXData: [],
      memoryConfig: {
        legend: {
          data: [],
          top: '20',
        },
        series: [],
        unit: ' %',
        yMin: 0,
        yMax: 100,
      },
      // 温度
      gpuTemperatureXData: [],
      gpuTemperatureConfig: {
        legend: {
          data: [],
          top: '20',
        },
        series: [],
        unit: ' ℃',
        yMin: 0,
        yMax: '100',
      },
      // 功耗
      gpuEnergyXData: [],
      gpuEnergyConfig: {
        legend: {
          data: [],
          top: '20',
        },
        series: [],
        unit: ' W',
        yMin: 0,
        yMax: '300',
      },
    };
  },

  mounted() {
    this.durations = DURATIONS;
    this.refreshtimes = REFRESHTIMES;
    // 获取当前node节点
    this.getNodeList();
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
      this.getTimeAndStep();
      // 业务数据
      this.getNodeGpuUsedRatio();
      this.getNodeGpuMemoryUsedRatio();
      this.getNodeGpuPowerUsed();
      this.getNodeGpuTemperature();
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
      this.previousTime = (this.getCurrentTime() - this.range * 60 * 60 * 1000) / 1000; // 一个小时是60*60*1000毫秒
    },


    // 获取当前时间的时间戳
    getCurrentTime() {
      return new Date().getTime();
    },

    // 基础选项操作
    changeSelection(str, flag = false) {
      console.log('Base: ', str);
      flag ? this.selectedGpu = "All" : null;
      this.getNodeGpuList();
      this.init();
    },
    // gpu选项操作
    changeSelectionGpu(str) {
      console.log('GPU: ', str);
      this.init();
    },

    // 获取所有node节点列表
    getNodeList() {
      const currentTime = this.getCurrentTime() / 1000;
      GpuMonitorService.getGpuNodeList(currentTime).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const data = res.data.result;
          const nodeArr = [];
          const nodeArrAll = []; // GPU卡使用
          data.forEach((item) => {
            if (nodeArr.indexOf(item.metric.instance) === -1) {
              nodeArrAll.push(item.metric);
              const isHave = nodeArr.filter(hitem => hitem.instance === item.metric.instance);
              if (isHave.length === 0) {
                nodeArr.push(item.metric);
              }
            }
          });
          this.nodeList = nodeArr;
          this.nodeListAll = nodeArrAll;
          const select = nodeArr[0];
          this.selectedNode = select.instance;
          this.init(true);
          this.getNodeGpuList();
        }
      });
    },

    // 获取当前节点GPU列表
    getNodeGpuList() {
      const nodeList = this.nodeListAll.filter(item => item.instance === this.selectedNode);
      const gpuList = nodeList.map(item => `GPU-${item.gpu}`);
      gpuList.unshift('All');
      this.gpuList = gpuList;
    },

    // 过滤gpu数据，按正序排列数组
    ascendingSortGpuData(gpuData) {
      // console.log('gpuData', gpuData);
      // console.log('选择', this.selectedNode, this.gpuList, this.selectedGpu);
      const sortData = [];
      gpuData.forEach((item) => {
        // const number = Number(item.metric.gpu || item.metric.index);
        const number = this.selectedGpu;
        sortData[number] = item;
      });
      sortData.filter(item => item !== '');
      // console.log('sortData', sortData);
      return sortData;
    },

    // 数据解构 返回GPU监控结构化数据
    monitorDataDestruction(gpuData) {
      const destruction = {
        legendData: [],
        seriesData: [],
        xData: {},
      };
      gpuData.forEach((item, index) => {
        const useData = this.getMonitorRatioData(item.values);
        const xdata = useData[0];
        const ydata = useData[1];
        let color = '';
        // 设置x轴数据
        if (this.selectedGpu === 'All' && index === 0) {
          destruction.xData = xdata;
        } else {
          destruction.xData = xdata;
        }
        // 设置图例（legend）的名字
        destruction.legendData.push({
          // name: `GPU-${item.metric.gpu || item.metric.index}`,
          name: `GPU-${this.selectedGpu}`,
          icon: 'circle',
        });
        // 获取当前线的颜色
        if (gpuData.length > 1) {
          color = this.getTheColor(index);
        } else {
          color = this.getTheColor(Number(item.metric.gpu || item.metric.index));
        }
        // 数据处理
        destruction.seriesData.push({
          // 设置图例（legend）的名字
          // name: `GPU-${item.metric.gpu || item.metric.index}`,
          name: `GPU-${this.selectedGpu}`,
          // 设置y轴数据
          data: ydata,
          type: 'line',
          symbol: "none",
          color: color[0],
          areaStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 0,
              y2: 1,
              colorStops: [{
                offset: 0, color: color[1] // 0% 处的颜色
              }, {
                offset: 0.6, color: '#fff' // 60% 处的颜色
              }],
              global: false // 缺省为 false
            }
          },
        });
      });
      return destruction;
    },

    // 获取指定node的所有GPU的平均使用率
    getNodeGpuUsedRatio() {
      const chooseNode = this.nodeList.filter(item => item.instance === this.selectedNode)[0];
      let params = '';
      if (this.selectedGpu !== 'All') {
        params = `avg(DCGM_FI_DEV_GPU_UTIL{gpu="${this.selectedGpu.split('-')[1]}", Hostname="${chooseNode.Hostname}"})`;
      } else {
        params = `avg(DCGM_FI_DEV_GPU_UTIL{Hostname="${chooseNode.Hostname}"})`;
      }
      GpuMonitorService.getNodeGpuUsedRatio(params, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        if (res.status === 'success' && res.data.result.length) {
          const gpuData = this.ascendingSortGpuData(res.data.result);
          // const gpuList = [this.selectedGpu];
          let monitorData = {};
          // 收集GPU名称
          // gpuData.forEach((item) => {
          //   gpuList.push(`GPU-${item.metric.gpu}`);
          // });
          // 选项
          // if (this.selectedGpu === 'All') {
          //   monitorData = this.monitorDataDestruction(gpuData);
          //   this.gpuUsedConfig.legend.right = 'auto';
          // } else {
          //   const index = this.gpuList.indexOf(this.selectedGpu) - 1;
          //   monitorData = this.monitorDataDestruction([gpuData[index]]);
          // }
            monitorData = this.monitorDataDestruction([gpuData[this.selectedGpu]]);
            // console.log('monitorData', monitorData);
          // gpu卡列表
          // this.getNodeGpuList(gpuList);
          // 更新监控数据
          this.gpuUsedXData = monitorData.xData;
          this.gpuUsedConfig.legend.data = monitorData.legendData;
          this.gpuUsedConfig.series = monitorData.seriesData;
        } else {
          // this.getNodeGpuList();
          this.gpuUsedXData = this.getXaxisEmptyData();
          // this.gpuUsedConfig = {};
        }
      });
    },

    // 获取node的GPU内存使用率
    getNodeGpuMemoryUsedRatio() {
      const chooseNode = this.nodeList.filter(item => item.instance === this.selectedNode)[0];
      let params = '';
      if (this.selectedGpu !== 'All') {
        params = `avg(DCGM_FI_DEV_MEM_COPY_UTIL{gpu="${this.selectedGpu.split('-')[1]}", Hostname="${chooseNode.Hostname}"})`;
      } else {
        params = `avg(DCGM_FI_DEV_MEM_COPY_UTIL{Hostname="${chooseNode.Hostname}"})`;
      }
      GpuMonitorService.getNodeGpuMemoryUsedRatio(params, this.previousTime, this.currentTime, this.step).then((res) => {
        if (res.status === 'success' && res.data.result.length) {
          const memoryData = this.ascendingSortGpuData(res.data.result);
          let monitorData = {};
          // 选项
          // if (this.selectedGpu === 'All') {
          //   monitorData = this.monitorDataDestruction(memoryData);
          // } else {
          //   const index = this.gpuList.indexOf(this.selectedGpu) - 1;
          //   monitorData = this.monitorDataDestruction([memoryData[index]]);
          // }
          monitorData = this.monitorDataDestruction([memoryData[this.selectedGpu]]);
          // console.log('monitorData', monitorData);
          // 更新监控数据
          this.memoryXData = monitorData.xData;
          this.memoryConfig.legend.data = monitorData.legendData;
          this.memoryConfig.series = monitorData.seriesData;
        } else {
          this.memoryXData = this.getXaxisEmptyData();
          // this.memoryConfig = {};
        }
      });
    },

    // 获取指定node的所有GPU的能耗
    getNodeGpuPowerUsed() {
      const chooseNode = this.nodeList.filter(item => item.instance === this.selectedNode)[0];
      let params = '';
      if (this.selectedGpu !== 'All') {
        params = `avg(DCGM_FI_DEV_POWER_USAGE{gpu="${this.selectedGpu.split('-')[1]}", Hostname="${chooseNode.Hostname}"})`;
      } else {
        params = `avg(DCGM_FI_DEV_POWER_USAGE{Hostname="${chooseNode.Hostname}"})`;
      }
      GpuMonitorService.getNodeGpuPowerUsed(params, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        if (res.status === 'success' && res.data.result.length) {
          const powerData = this.ascendingSortGpuData(res.data.result);
          let monitorData = {};
          // 选项
          // if (this.selectedGpu === 'All') {
          //   monitorData = this.monitorDataDestruction(powerData);
          // } else {
          //   const index = this.gpuList.indexOf(this.selectedGpu) - 1;
          //   monitorData = this.monitorDataDestruction([powerData[index]]);
          // }
          monitorData = this.monitorDataDestruction([powerData[this.selectedGpu]]);
          // console.log('monitorData', monitorData);
          // 更新监控数据
          this.gpuEnergyXData = monitorData.xData;
          this.gpuEnergyConfig.legend.data = monitorData.legendData;
          this.gpuEnergyConfig.series = monitorData.seriesData;
        } else {
          this.gpuEnergyXData = this.getXaxisEmptyData();
          // this.gpuEnergyConfig = {};
        }
      });
    },

    // 获取指定node所有GPU的温度
    getNodeGpuTemperature() {
      const chooseNode = this.nodeList.filter(item => item.instance === this.selectedNode)[0];
      let params = '';
      if (this.selectedGpu !== 'All') {
        params = `avg(DCGM_FI_DEV_GPU_TEMP{gpu="${this.selectedGpu.split('-')[1]}", Hostname="${chooseNode.Hostname}"})`;
      } else {
        params = `avg(DCGM_FI_DEV_GPU_TEMP{Hostname="${chooseNode.Hostname}"})`;
      }
      GpuMonitorService.getNodeTemperature(params, this.previousTime, this.currentTime, this.step).then((res) => { // eslint-disable-line
        if (res.status === 'success' && res.data.result.length) {
          const temperatureData = this.ascendingSortGpuData(res.data.result);
          let monitorData = {};
          // 选项
          // if (this.selectedGpu === 'All') {
          //   monitorData = this.monitorDataDestruction(temperatureData);
          // } else {
          //   const index = this.gpuList.indexOf(this.selectedGpu) - 1;
          //   monitorData = this.monitorDataDestruction([temperatureData[index]]);
          // }
          monitorData = this.monitorDataDestruction([temperatureData[this.selectedGpu]]);
          // console.log('monitorData', monitorData);
          // 更新监控数据
          this.gpuTemperatureXData = monitorData.xData;
          this.gpuTemperatureConfig.legend.data = monitorData.legendData;
          this.gpuTemperatureConfig.series = monitorData.seriesData;
        } else {
          this.gpuTemperatureXData = this.getXaxisEmptyData();
          // this.gpuTemperatureConfig = {};
        }
      });
    },

    // 图表中线的颜色
    getTheColor(index) {
      if (index === 0) {
        // return ["rgb(148, 189, 250)", "rgb(148, 189, 250, 0.3)"];
        return ["rgb(219, 112, 147)", "rgb(219, 112, 147, 0.3)"];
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
      // return ["rgb(219, 112, 147)", "rgb(219, 112, 147, 0.3)"];
      return ["rgb(148, 189, 250)", "rgb(148, 189, 250, 0.3)"];
    },
  },
};
