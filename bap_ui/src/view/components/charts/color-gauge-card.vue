<template>
  <div class="color-card-container">
    <div class="header-container">
      <div class="title">{{ cardTitle }}</div>
    </div>

    <div class="chart-container">
      <v-chart :forceFit="true" :height="height" :data="data" :scale="scale" :animate="false">
        <v-coord type="polar" :startAngle="-202.5" :endAngle="22.5" :radius="0.75"></v-coord>
        <v-axis
          dataKey="value"
          :zIndex="2"
          :line="null"
          :label="axisLabel"
          :subTickCount="4"
          :subTickLine="axisSubTickLine"
          :tickLine="axisTickLine"
          :grid="null"
        ></v-axis>
        <v-axis dataKey="1" :show="false"></v-axis>
        <v-series
          gemo="point"
          position="value*1"
          shape="pointer"
          color="#8C8C8C"
          :active="false"
        ></v-series>
        <v-guide type="arc" :zIndex="0" :top="false" :start="arcGuideBgStart" :end="arcGuideBgEnd" :vStyle="arcGuideBgStyle"></v-guide>
        <v-guide type="arc" :zIndex="1" :start="arcGuideLowStart" :end="arcGuideLowEnd" :vStyle="arcGuideLowStyle"></v-guide>
        <v-guide type="arc" :zIndex="1" :start="arcGuideMidStart" :end="arcGuideMidEnd" :vStyle="arcGuideMidStyle"></v-guide>
        <v-guide type="arc" :zIndex="1" :start="arcGuideHighStart" :end="arcGuideHighEnd" :vStyle="arcGuideHighStyle"></v-guide>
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
      y: 0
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
        lineCap: 'round'
      }
    });
    return container.addShape('circle', {
      attrs: {
        x: center.x,
        y: center.y,
        r: 9.75,
        stroke: cfg.color,
        lineWidth: 4.5,
        fill: '#fff'
      }
    });
  }
});

const scale = [{
  dataKey: 'value',
  min: 0,
  max: 100,
  tickInterval: 20,
  nice: false
}];

const color = ['#0086FA', '#FFBF00', '#F5222D'];

export default {
  name: 'ColorGaugeCard',

  props: {
    cardTitle: { type: String, default: 'color-gauge' },
    data: { type: Array, default: () => {} },
  },

  watch: {
    data: {
      immediate: true,
      handler() {
        this.arcGuideLowStart = [0, 0.945];
        this.arcGuideLowEnd = [Math.max(0, Math.min(33, this.data[0].value)), 0.945];
        this.arcGuideLowStyle = {
          stroke: color[0],
          lineWidth: 14,
        };
        this.arcGuideMidStart = [33, 0.945];
        this.arcGuideMidEnd = [Math.max(33, Math.min(66, this.data[0].value)), 0.945];
        this.arcGuideMidStyle = {
          stroke: color[1],
          lineWidth: 14,
        };
        this.arcGuideHighStart = [66, 0.945];
        this.arcGuideHighEnd = [Math.max(66, Math.min(100, this.data[0].value)), 0.945];
        this.arcGuideHighStyle = {
          stroke: color[2],
          lineWidth: 14,
        };

        this.htmlGuidePosition = ['50%', '95%'];
        this.htmlGuideHtml = `
          <div style="width: 300px;text-align: center;">
            <p style="font-size: 24px;color: #545454;margin: 0;">${(this.data[0].value)}%</p>
          </div>
        `;
      }
    },
  },

  data() {
    return {
      height: 300,
      scale: scale,

      axisLabel: {
        offset: -16,
        textStyle: {
          fontSize: 14,
          textAlign: 'center',
          textBaseline: 'middle'
        }
      },
      axisSubTickLine: {
        length: -8,
        stroke: '#fff',
        strokeOpacity: 1,
      },
      axisTickLine: {
        length: -17,
        stroke: '#fff',
        strokeOpacity: 1,
      },

      arcGuideBgStart: [0, 0.945],
      arcGuideBgEnd: [100, 0.945],
      arcGuideBgStyle: {
        stroke: '#CBCBCB',
        lineWidth: 14,
      },

      arcGuideLowStart: [0, 0.945],
      arcGuideLowEnd: [Math.max(0, Math.min(33, this.data[0].value)), 0.945],
      arcGuideLowStyle: {
        stroke: color[0],
        lineWidth: 14,
      },
      arcGuideMidStart: [33, 0.945],
      arcGuideMidEnd: [Math.max(33, Math.min(66, this.data[0].value)), 0.945],
      arcGuideMidStyle: {
        stroke: color[1],
        lineWidth: 14,
      },
      arcGuideHighStart: [66, 0.945],
      arcGuideHighEnd: [Math.max(66, Math.min(100, this.data[0].value)), 0.945],
      arcGuideHighStyle: {
        stroke: color[2],
        lineWidth: 14,
      },

      htmlGuidePosition: ['50%', '95%'],
      htmlGuideHtml: `
        <div style="width: 300px;text-align: center;">
          <p style="font-size: 24px;color: #545454;margin: 0;">${(this.data[0].value)}%</p>
        </div>
      `,
    };
  },
};
</script>

<style lang="scss">
.color-card-container {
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
    margin-top: -30px;
  }
}
</style>
