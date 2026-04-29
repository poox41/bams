<!--
 * @Description: 指标展示
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-14 16:34:08
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-12 11:08:18
-->
<template>
  <div class="indicators-item" :style="{...calcProgressStyle}">
    <p class="item-title">{{title}}</p>
    <p class="item-memo">{{total}}</p>
    <el-progress v-if="!isSelf" :percentage="percentage" :color="color" :stroke-width="10" :show-text="false"></el-progress>
    <div class="sectorMarks" v-if="isSelf">
      <div class="setctor-one" :style="{background: color,width: `${percentage}%`}"></div>
      <div class="setctor-three" :style="{background: preThreeColor,width: `${percentageThree}%`}"></div>
      <div class="setctor-two" :style="{background: preTwoColor,width: `${percentageTwo}%`}"></div>
    </div>
    <div class="item-situation">
      <div class="situation-tag"></div>
      <div class="situation-memo">{{use}}</div>
      <div v-if="prectentageTwpMsg" class="situation-tag-two"></div>
      <div v-if="prectentageTwpMsg" class="situation-memo">{{prectentageTwpMsg}}</div>
      <div v-if="prectenageThreeMsg" class="situation-tag-three"></div>
      <div v-if="prectenageThreeMsg" class="situation-memo">{{prectenageThreeMsg}}</div>
      <!-- <div v-if="!isSelf" class="situation-tag-white"></div>
      <div v-if="!isSelf" class="situation-memo">{{remaining}}</div> -->
    </div>

  </div>
</template>
<script>
export default {
  props: {
    title: { type: String, default: "" },
    percentage: { type: Number, default: 0 },
    total: { type: String, default: "" },
    use: { type: String, default: "" },
    remaining: { type: String, default: "" },
    color: { type: String, default: '#18B073' },
    preTwoColor: { type: String, default: '#FAFDFF' },
    preThreeColor: { type: String, default: '#fbb64f' },
    isSelf: { type: Boolean, default: false },
    percentageTwo: { type: Number, default: 0 },
    prectentageTwpMsg: { type: String, default: "" },
    percentageThree: { type: Number, default: 0 },
    prectenageThreeMsg: { type: String, default: "" },
  },
  computed: {
    calcProgressStyle() {
      return { '--progress-color': this.color, "--pre-two-color": this.preTwoColor, "--pre-three-color": this.preThreeColor };
    },
  }
};
</script>
<style lang="scss" scoped>
.indicators-item {
  width: calc(20% - 10px);
  // min-width: 260px;
  padding: 15px 20px;
  background-color: #fff;
  margin-right: 10px;
  margin-bottom: 10px;
  box-sizing: border-box;
  .item-title {
    font-size: 16px;
    margin-bottom: 15px;
  }
  .item-memo {
    font-size: 14px;
    margin-bottom: 10px;
    color: #505660;
  }
  .item-situation {
    display: flex;
    align-items: center;
    color: #9C9C9C;
    font-size: 12px;
    margin-top: 10px;
    .situation-memo {
      margin-right: 10px;
    }
    .situation-tag {
      width: 8px;
      height: 8px;
      margin-right: 4px;
      background-color: var(--progress-color);
    }
    .situation-tag-white {
      width: 7px;
      height: 7px;
      margin-right: 4px;
      border: 1px solid #DADBDD;
      background-color: var(--pre-two-color);
    }
    .situation-tag-two {
      width: 7px;
      height: 7px;
      margin-right: 4px;
      border: 1px solid #DADBDD;
      background-color: var(--pre-two-color);
    }
    .situation-tag-three {
      width: 8px;
      height: 8px;
      margin-right: 4px;
      background: var(--pre-three-color);
    }
  }
  .sectorMarks {
    width: 100%;
    height: 10px;
    background: #FAFDFF;
    border: 1px solid #DADBDD;
    display:flex;
  }
}
/deep/  .el-progress-bar__outer, /deep/  .el-progress-bar__inner {
  border-radius: 0 !important;
}
/deep/  .el-progress-bar__outer {
  border: 1px solid #DADBDD;
  background-color: #FAFDFF;
}
</style>
