<template>
  <div class="chart_container">
    <div ref="line_chart" id="line_chart" :style="userStyle.style"></div>
  </div>
</template>

<script>
export default {
  name: 'LineChart',
  data() {
    return {
      configData: {
        series: [],
      },
      clearStatus: false,
    };
  },

  props: {
    xData: { type: Array, default: () => [] },
    config: { type: Object, default: () => {} },
    userStyle: { type: Object, default: () => {} },
  },

  watch: {
    xData: {
      immediate: false,
      handler() {
        this.drawLine();
      },
    },
    config: {
      deep: true,
      immediate: false,
      handler(newObj) {
        this.configData = newObj;
        this.drawLine();
      },
    },
    'configData.series': {
      handler(newObj, oldObj) {
        if (newObj && newObj.length !== oldObj.length) {
          this.clearStatus = true;
        }
      },
    }
  },

  mounted() {
    // this.drawLine();
  },

  methods: {
    getDrawWidth() {
      const bw = document.getElementById('canvasBox').offsetWidth * Number(this.userStyle.scale);
      const w = `${bw - 20}px`;
      return w;
    },
    drawLine() {
      document.getElementById('line_chart').style.width = this.getDrawWidth(); // eslint-disable-line
      // 基于准备好的dom，初始化echarts实例
      const myChart = this.$echarts.init(this.$refs.line_chart);

      // 清理旧数据
      if (this.clearStatus) {
        // console.log('canvas clear!');
        myChart.clear();
        this.clearStatus = false;
      }

      // 绘制图表
      myChart.setOption({
        grid: {
          left: 30,
          right: 30,
          bottom: 40,
        },
        tooltip: {
          trigger: 'axis',
          formatter: (params) => {
            const { unit = '' } = this.configData || {};
            // console.log('unit: ', unit);
            var relVal = params[0].name;
            params.forEach((item) => {
              const { seriesName = '', value = '' } = item;
              relVal += `<br/> ${seriesName} : ${value}${unit}`;
            });
            return relVal;
          },
          axisPointer: { // 坐标轴指示器，坐标轴触发有效
            animation: false,
            type: 'line', // 默认为直线，可选为：'line' | 'shadow'
            lineStyle: {
              color: 'rgb(153, 160, 170)',
              width: 2,
            }
          },
          backgroundColor: 'rgb(0,0,0,0.8)',
        },
        legend: this.config.legend,
        toolbox: {
          feature: {
            dataZoom: {
              yAxisIndex: 'none'
            },
            restore: { show: true },
            saveAsImage: { show: true, type: 'png' },
          },
          top: '12',
          right: '20',
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: this.xData,
          axisTick: {
            show: false,
          },
          axisLine: {
            lineStyle: {
              color: "rgb(228,231,236)",
              width: 3,
            }
          },
          axisLabel: {
            textStyle: {
              color: "rgb(156, 163, 174)",
            }
          },
          splitNumber: 5,
        },
        yAxis: {
          show: false,
          min: this.config.yMin,
          max: this.config.yMax,
          // type: 'value',
          // axisLabel: {
          //     formatter: `{value}${this.config.unit}`
          // }
          // max: function(value) {
          //   return value.min + 3;
          // },
        },
        series: this.config.series,
      }, false);
    },
  }
};
</script>

<style lang="scss" scoped>
  .chart_container {
    background-color: #fff;
    box-shadow: 0 2px 4px rgba($color: #000000, $alpha: 0.09);
    border-radius: 8px;
  }
</style>
