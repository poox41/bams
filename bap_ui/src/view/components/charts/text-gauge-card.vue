<template>
  <div class="text-gauge-card-container">
    <div class="header-container">
      <div class="title">{{ cardTitle }}</div>
    </div>

    <div class="chart-container">
      <v-chart :forceFit="true" :height="height" :data="data" :scale="scale1">
        <v-coord type="polar" :startAngle="-202.5" :endAngle="22.5" :radius="0.75"></v-coord>
        <v-axis
          dataKey="value"
          :zIndex="2"
          :line="null"
          :label="axisLabel"
          :tickLine="null"
          :grid="null"
        ></v-axis>
        <v-axis dataKey="1" :show="false"></v-axis>
        <v-series
          gemo="point"
          position="value*1"
          shape="pointer"
          color="#086ecc"
          :active="false"
        ></v-series>
        <v-guide
          type="line"
          :start="lineGuide1Start"
          :end="lineGuide1End"
          :lineStyle="lineGuide1LineStyle"
        ></v-guide>
        <v-guide
          type="line"
          :start="lineGuide2Start"
          :end="lineGuide2End"
          :lineStyle="lineGuide2LineStyle"
        ></v-guide>
        <v-guide
          type="line"
          :start="lineGuide3Start"
          :end="lineGuide3End"
          :lineStyle="lineGuide3LineStyle"
        ></v-guide>
        <v-guide
          type="arc"
          :zIndex="0"
          :top="false"
          :start="arcGuide1Start"
          :end="arcGuide1End"
          :vStyle="arcGuide1Style"
        ></v-guide>
        <v-guide
          type="arc"
          :zIndex="1"
          :start="arcGuide2Start"
          :end="arcGuide2End"
          :vStyle="arcGuide2Style"
        ></v-guide>
        <v-guide
          type="html"
          :position="htmlGuidePosition"
          :html="htmlGuideHtml"
        ></v-guide>
      </v-chart>
    </div>
  </div>
</template>

<script>
import { registerShape } from 'viser-vue';

registerShape('point', 'pointer', {
  draw(cfg, container) {
    let point = cfg.points[0]; // 获取第一个标记点
    point = this.parsePoint(point);
    const center = this.parsePoint({ // 获取极坐标系下画布中心点
      x: 0,
      y: 0,
    });
    // 绘制指针
    container.addShape('line', {
      attrs: {
        x1: center.x,
        y1: center.y,
        x2: point.x,
        y2: point.y + 15,
        stroke: cfg.color,
        lineWidth: 5,
        lineCap: 'round',
      },
    });
    return container.addShape('circle', {
      attrs: {
        x: center.x,
        y: center.y,
        r: 9.75,
        stroke: cfg.color,
        lineWidth: 4.5,
        fill: '#fff',
      },
    });
  },
});

const scale = [{
  dataKey: 'value',
  min: 0,
  max: 9,
  ticks: [2.25, 3.75, 5.25, 6.75],
  nice: false,
}];

export default {
  name: 'TextGaugeCard',

  props: {
    cardTitle: { type: String, default: 'text-gauge' },
    data: { type: Array, default: () => {} },
  },

  watch: {
    data: {
      immediate: true,
      handler() {
        this.htmlGuideHtml = `
          <div style="width: 300px;text-align: center;">
            <p style="font-size: 24px;color: #545454;margin: 0;">${this.data[0].value * 10}%</p>
          </div>
        `;
        this.arcGuide2End = [this.data[0].value, 0.945];
      },
    },
  },

  data() {
    return {
      height: 270,
      // data1: this.data,
      scale1: scale,

      axisLabel: {
        offset: -20,
        formatter: (val) => {
          if (val === '2.25') {
            return '优';
          } if (val === '3.75') {
            return '良';
          } if (val === '5.25') {
            return '中';
          }
          return '差';
        },
        textStyle: {
          fontSize: 12,
          textAlign: 'center',
        },
      },

      lineGuide1Start: [3, 0.905],
      lineGuide1End: [3.0035, 0.85],
      lineGuide1LineStyle: {
        stroke: '#19AFFA',
        lineDash: null,
        lineWidth: 3,
      },

      lineGuide2Start: [4.5, 0.905],
      lineGuide2End: [4.5, 0.85],
      lineGuide2LineStyle: {
        stroke: '#19AFFA',
        lineDash: null,
        lineWidth: 3,
      },

      lineGuide3Start: [6, 0.905],
      lineGuide3End: [6.0035, 0.85],
      lineGuide3LineStyle: {
        stroke: '#19AFFA',
        lineDash: null,
        lineWidth: 3,
      },

      arcGuide1Start: [0, 0.945],
      arcGuide1End: [9, 0.945],
      arcGuide1Style: {
        stroke: '#CBCBCB',
        lineWidth: 18,
      },

      arcGuide2Start: [0, 0.945],
      arcGuide2End: [this.data[0].value, 0.945],
      arcGuide2Style: {
        stroke: '#086ecc',
        lineWidth: 18,
      },

      htmlGuidePosition: ['50%', '95%'],
      htmlGuideHtml: `
        <div style="width: 300px;text-align: center;">
          <p style="font-size: 24px;color: #545454;margin: 0;">${this.data[0].value * 10}%</p>
        </div>
      `,
    };
  },
};
</script>

<style lang="scss">
.text-gauge-card-container {
  height: 270px;
  width: 430px;
  background-color: white;
  .header-container {
    height: 50px;
    // border-bottom: 2px solid #EBEDF2;
    display: flex;
    .title {
      font-size: 16px;
      font-weight: bold;
      margin: 16px 0 16px 16px;
    }
  }
  .chart-container {
    height: 220px;
    width: 430px;
    margin-left: -30px;
  }
}
</style>
