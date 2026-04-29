<template>
  <div id="myChart" :style="{width: '430px', height: '270px'}"></div>
</template>

<script>
export default {
  name: 'DoubleYAxis',

  props: {
    cardTitle: { type: String, default: '' },
    xData: { type: Array, default: () => {} },
    yData1: { type: Array, default: () => {} },
    yData2: { type: Array, default: () => {} },
    yData3: { type: Array, default: () => {} },
  },

  mounted() {
    this.drawLine();
  },

  watch: {
    xData: {
      immediate: false,
      handler() {
        this.drawLine();
      },
    },
  },

  methods: {
    drawLine() {
      // 基于准备好的dom，初始化echarts实例
      const myChart = this.$echarts.init(document.getElementById('myChart'));
      // 绘制图表
      myChart.setOption({
        title: {
          text: this.cardTitle,
          textAlign: 'left',
          padding: [10, 0, 0, 10]
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: { // 坐标轴指示器，坐标轴触发有效
            animation: false,
            type: 'line' // 默认为直线，可选为：'line' | 'shadow'
          },
          backgroundColor: 'rgb(0,0,0,0.6)',
        },
        grid: {
          left: '3%',
          right: '3%',
          bottom: '3%',
          top: 70,
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: this.xData,
          axisTick: {
            show: false,
          },
          axisLine: {
            onZero: false,
          },
          axisLabel: {
            textStyle: {
              color: "#000",
            }
          }
        },
        yAxis: [{
          name: 'GPU(内存)使用率',
          type: 'value',
          min: 0,
          max: 100,
          axisTick: {
            show: false,
          },
          splitLine: {
            show: true,
            lineStyle: {
              type: 'dashed',
              color: '#E8E8E8',
            }
          },
          axisLabel: {
            formatter: '{value}%'
          },
        }, {
          name: 'share数量',
          type: 'value',
          min: 0,
          max: 8,
          axisTick: {
            show: false,
          },
          splitLine: {
            show: true,
            lineStyle: {
              type: 'dashed',
              color: '#E8E8E8',
            }
          },
          axisLabel: {
            formatter: '{value}个'
          },
          splitNumber: 4,
        }],
        series: [{
          name: 'GPU使用率',
          symbol: "none",
          data: this.yData1,
          type: 'line',
          color: '#086ecc',
        }, {
          name: 'GPU内存使用率',
          symbol: "none",
          data: this.yData3,
          type: 'line',
          color: 'rgb(244, 204, 73)',
        }, {
          name: 'share数量',
          symbol: "none",
          data: this.yData2,
          type: 'line',
          yAxisIndex: 1,
          color: 'rgb(97, 190, 103)',
        }]
      });
    },
  },
};
</script>

<style lang="scss">
  #myChart {
    background-color: #fff;
  }
</style>
