<template>
  <div class="line-chart-card-container">
    <div class="header-container">
      <div class="title">{{ cardTitle }}</div>
    </div>
    <div class="chart-container">
      <v-chart :forceFit="true" :height="height" :data="data" :scale="scale">
        <v-tooltip />
        <v-axis />
        <v-line position="key*value" />
      </v-chart>
    </div>
  </div>
</template>

<script>
export default {
  name: 'LineChartCard',

  props: {
    cardTitle: { type: String, default: 'line-chart' },
    data: { type: Array, default: () => {} },
    scale: { type: Array, default: () => {} },
  },

  data() {
    return {
      height: 270,
    };
  },
};
</script>

<style lang="scss">
.line-chart-card-container {
  height: 270px;
  width: 376px;
  background-color: white;
  .header-container {
    height: 50px;
    // border-bottom: 2px solid #EBEDF2;
    display: flex;
    .title {
      font-size: 14px;
      font-weight: 600;
      margin: 16px 0 16px 16px;
    }
  }
  .chart-container {
    height: 220px;
    width: 376px;
    margin-left: -20px;
  }
}

.g2-tooltip {
  background-color: rgba($color: #000000, $alpha: 0.75) !important;
  color: white !important;
  box-shadow: 0px 2px 8px rgba($color: #000000, $alpha: 0.15) !important;
}
</style>
