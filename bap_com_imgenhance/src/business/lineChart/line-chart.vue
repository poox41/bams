<!--
 * @Description: 折线图
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-05-19 14:02:41
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-05-19 16:11:27
-->
<template>
  <div :id="id" class="topo-line-chart">
    <div class="line-chart-label">{{ title }}</div>
    <span v-if="!chartData.length" class="line-no-data">暂无数据</span>
  </div>
</template>

<script>
import { Chart } from '@antv/g2'
import { formatTime, parseTime } from '@/utils/index'
export default {
  props: {
    id: {
      type: String,
      default: 'chart'
    },
    height: {
      type: Number,
      default: 180
    },
    data: {
      type: Array,
      default: null
    },
    title: {
      type: String,
      default: ''
    },
    // scale option
    valueOption: {
      type: Object,
      default () {
        return {}
      }
    },
    tooltip: {
      type: Object,
      default () {
        return {}
      }
    }
  },
  data() {
    return {
      chart: null,
      chartData: []
    }
  },
  watch: {
    data: function(newVal, oldVal) {
      this.init(newVal)
    }
  },
  mounted() {
    this.init(this.data)
  },
  methods: {
    init(data = []) {
      // 数据组合
      this.chartData = []
      // 数组组装格式{'name': '04.01.2016','value': 126.12, cName: '25555555'},
      // y轴最小值
      let yMin = 99999
      data.forEach((item) => {
        // 去除NaN的情况
        if (item[1] !== 'NaN') {
          if (Number(item[1]) < yMin) {
            yMin = parseInt(Number(item[1]))
          }
          const obj = {
            'name': formatTime(new Date(item[0]), '{h}:{i}'),
            'value': Number(Number(item[1]).toFixed(2)),
            'cName': item[0]
          }
          this.chartData.push(obj)
        }
      })
      if (!this.chartData.length) {
        return
      }
      const chart = new Chart({
        container: this.id,
        autoFit: true,
        height: this.height
      })
      chart.data(this.chartData)
      chart.scale({
        name: {
          tickCount: 5
        },
        value: yMin !== 99999 ? {
          nice: true,
          // 相对最小值定义
          min: yMin - 3 < 0 ? 0 : yMin - 3,
          ...this.valueOption
        } : {
          nice: true,
          ...this.valueOption
        }
      })
      chart.axis('value', {
        grid: {
          line: {
            style: {
              lineWidth: 1, // 设置线的宽度
              lineDash: [2, 4] // 设置虚线样式
            }
          }
        }
      })
      chart.tooltip({
        showCrosshairs: true,
        shared: true,
        title: (title, datum) => parseTime(new Date(datum['cName'] * 1000), '{m}-{d} {h}:{i}'),
        // 模板自定义
        itemTpl: `
          <div style="margin-bottom: 10px;list-style:none;">
          <span style="background-color:{color};" class="g2-tooltip-marker"></span>
          {name}: {value}
          </div>
        `
      })
      chart
        .line()
        .position('name*value')
        .shape('circle')
        .tooltip('name*value', (name, value) => ({
          name: this.tooltip.label,
          value: `${value} ${this.tooltip.unit}`
        }))
      chart.render()
    }
  }
}
</script>
<style lang="scss" scoped>
@import '@/styles/variables.scss';

.topo-line-chart {
  min-height: 170px;
  margin-top: 68px;
  padding: 0 25px 0 20px;
  position: relative;
  .line-chart-label{
    position: absolute;
    left: 20px;
    top: -38px;
    font-size: 14px;
    color: $textTile;
    font-weight: bold;
  }
  .line-no-data{
    position: absolute;
    left: 50%;
    top: 50%;
    font-size: 14px;
    transform: translate(-50%,-50%);
    color: #999;
  }
}
</style>
