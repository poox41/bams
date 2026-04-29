<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-05-19 16:37:23
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-09-26 10:24:05
-->
<template>
  <div :id="id" :class="['topo-line-chart',className]">
    <div class="line-chart-label" :style="{...labeAlignStyle}">{{ title }}</div>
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
      default: 240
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
    },
    className: {
      type: String,
      default: 'chart'
    },
    newVersion: {
      type: String,
      default: ''
    },
    oldVersion: {
      type: String,
      default: ''
    },
    unit: {
      type: String,
      default: ''
    },
    labeAlignStyle: {
      type: Object,
      default () {
        return {}
      }
    }
  },
  data() {
    return {
      chart: null,
      rData: {},
      max: 0,
      chartData: []
    }
  },
  watch: {
    data: function(newVal, oldVal) {
      this.init(newVal)
    }
  },
  mounted() {
    this.initChart()
    this.init(this.data)
  },
  methods: {
    // 折线图实例初始化
    initChart() {
      this.chart = new Chart({
        container: this.id,
        autoFit: true,
        height: this.height,
        appendPadding: [20, 0, 0, 0]
      })
    },
    // 折线图option
    init(data) {
      if (!data) return
      // 新旧版本数据组合
      const newVersionData = data.filter(item => item.metric.destination_version === this.newVersion)
      const oldVersionData = data.filter(item => item.metric.destination_version === this.oldVersion)
      this.chartData = this.refactorData(newVersionData[0], oldVersionData[0])
      if (!this.chartData.length) return
      this.chart.data(this.chartData)
      this.chart.scale({
        [this.oldVersion]: {
          min: 0,
          max: this.max + 20,
          nice: true
        },
        [this.newVersion]: {
          min: 0,
          max: this.max + 20,
          nice: true
        }
      })
      // 新版本存在时
      if (newVersionData.length) {
        this.chart.axis([this.oldVersion], false)
        this.chart.axis([this.newVersion], {
          grid: {
            line: {
              style: {
                lineWidth: 1, // 设置线的宽度
                lineDash: [2, 4] // 设置虚线样式
              }
            }
          }
        })
      } else {
        // 新版本不存在
        this.chart.axis([this.newVersion], false)
        this.chart.axis([this.oldVersion], {
          grid: {
            line: {
              style: {
                lineWidth: 1, // 设置线的宽度
                lineDash: [2, 4] // 设置虚线样式
              }
            }
          }
        })
      }
      this.chart.tooltip({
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
      const legendOption = {
        custom: true,
        position: 'top-right',
        offsetY: -5,
        items: []
      }
      // legend new
      if (newVersionData.length) {
        legendOption.items.push({
          name: this.newVersion,
          value: this.newVersion,
          marker: {
            symbol: 'line',
            style: { stroke: '#4496FF', lineWidth: 4 }
          }
        })
      }
      // legend old
      if (oldVersionData.length) {
        legendOption.items.push({
          name: this.oldVersion,
          value: this.oldVersion,
          marker: {
            symbol: 'line',
            style: { stroke: '#FD8644', lineWidth: 4 }
          }
        })
      }
      this.chart.legend(legendOption)
      if (newVersionData.length) {
        this.chart
          .line()
          .position(`date*${this.newVersion}`)
          .color('#4496FF')
          .shape('circle')
          .tooltip(`date*${this.newVersion}`, (name, value) => ({
            name: this.newVersion,
            value: value !== undefined ? `${value} ${this.unit}` : ''
          }))
      }
      if (oldVersionData.length) {
        this.chart
          .line()
          .position(`date*${this.oldVersion}`)
          .color('#FD8644')
          .shape('circle')
          .tooltip(`date*${this.oldVersion}`, (name, value) => ({
            name: this.oldVersion,
            value: value !== undefined ? `${value} ${this.unit}` : ''
          }))
      }
      this.chart.removeInteraction('legend-filter') // 自定义图例，移除默认的分类图例筛选交互
      this.chart.render()
    },
    // line-chart 数据组装
    refactorData(newVersionData, oldVersionData) {
      const chartData = []
      // x轴采用最长的
      if (newVersionData && oldVersionData) {
        if (newVersionData.values.length > oldVersionData.values.length) {
          newVersionData.values.forEach((ditem) => {
            // 去除NaN的情况
            let obj = {}
            if ((ditem[1]) !== 'NaN') {
              this.max = Number(Number(ditem[1]).toFixed(2)) > this.max ? Number(Number(ditem[1]).toFixed(2)) : this.max
              obj = {
                date: formatTime(new Date(ditem[0]), '{h}:{i}'),
                [this.newVersion]: Number(Number(ditem[1]).toFixed(2)),
                cName: ditem[0]
              }
            }
            oldVersionData.values.forEach((nitem, nIndex) => {
              // 去除NaN的情况
              if (nitem[1] !== 'NaN' && ditem[0] === nitem[0]) {
                this.max = Number(Number(nitem[1]).toFixed(2)) > this.max ? Number(Number(nitem[1]).toFixed(2)) : this.max
                if (JSON.stringify(obj) !== '{}') {
                  obj.backupDate = formatTime(new Date(nitem[0]), '{h}:{i}')
                  obj[this.oldVersion] = Number(Number(nitem[1]).toFixed(2))
                  return
                } else {
                  obj = {
                    date: formatTime(new Date(nitem[0]), '{h}:{i}'),
                    [this.oldVersion]: Number(Number(nitem[1]).toFixed(2)),
                    cName: nitem[0]
                  }
                }
              }
            })
            if (JSON.stringify(obj) !== '{}') {
              chartData.push(obj)
            }
          })
        } else {
          oldVersionData.values.forEach((ditem) => {
            // 去除NaN的情况
            let obj = {}
            if ((ditem[1]) !== 'NaN') {
              this.max = Number(Number(ditem[1]).toFixed(2)) > this.max ? Number(Number(ditem[1]).toFixed(2)) : this.max
              obj = {
                date: formatTime(new Date(ditem[0]), '{h}:{i}'),
                [this.oldVersion]: Number(Number(ditem[1]).toFixed(2)),
                cName: ditem[0]
              }
            }
            newVersionData.values.forEach((nitem, nIndex) => {
              // 去除NaN的情况
              if (nitem[1] !== 'NaN' && ditem[0] === nitem[0]) {
                this.max = Number(Number(nitem[1]).toFixed(2)) > this.max ? Number(Number(nitem[1]).toFixed(2)) : this.max
                if (JSON.stringify(obj) !== '{}') {
                  obj.backupDate = formatTime(new Date(nitem[0]), '{h}:{i}')
                  obj[this.newVersion] = Number(Number(nitem[1]).toFixed(2))
                  return
                } else {
                  obj = {
                    date: formatTime(new Date(nitem[0]), '{h}:{i}'),
                    [this.newVersion]: Number(Number(nitem[1]).toFixed(2)),
                    cName: nitem[0]
                  }
                }
              }
            })
            if (JSON.stringify(obj) !== '{}') {
              chartData.push(obj)
            }
          })
        }
      } else {
        // 只新版本存在
        if (newVersionData) {
          newVersionData && newVersionData.values.forEach((ditem) => {
          // 去除NaN的情况
            if ((ditem[1]) !== 'NaN') {
              this.max = Number(Number(ditem[1]).toFixed(2)) > this.max ? Number(Number(ditem[1]).toFixed(2)) : this.max

              const obj = {
                date: formatTime(new Date(ditem[0]), '{h}:{i}'),
                [this.newVersion]: Number(Number(ditem[1]).toFixed(2)),
                cName: ditem[0]
              }
              chartData.push(obj)
            }
          })
        }
        // 只旧版本存在
        if (oldVersionData) {
          oldVersionData && oldVersionData.values.forEach((ditem) => {
            this.max = Number(Number(ditem[1]).toFixed(2)) > this.max ? Number(Number(ditem[1]).toFixed(2)) : this.max
            // 去除NaN的情况
            if ((ditem[1]) !== 'NaN') {
              const obj = {
                date: formatTime(new Date(ditem[0]), '{h}:{i}'),
                [this.oldVersion]: Number(Number(ditem[1]).toFixed(2)),
                cName: ditem[0]
              }
              chartData.push(obj)
            }
          })
        }
      }
      return chartData
    }
  }
}
</script>
<style lang="scss" scoped>
@import '@/styles/variables.scss';
.topo-line-chart {
  width: 100%;
  position: relative;
  .line-chart-label{
    position: absolute;
    left: 0;
    top: 0px;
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
    text-align: center;
  }
}
</style>
