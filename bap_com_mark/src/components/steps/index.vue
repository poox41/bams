<!--
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2021-05-18 11:06:53
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-05-18 18:22:31
-->
<template>
  <el-steps :active="activeStep" simple align-center class="steps-title-container" :class="[calssName]">
    <el-step
      v-for="(item, index) in stepList"
      :key="index"
      :title="item"
      :icon="''"
      class="step-title"
      :active-step="activeStep === index + 1 ? activeStep : false"
      :is-finished="index + 1 < activeStep ? index+1 : false"
      :class="[`step-title-${index}`]"
    >
    </el-step>
  </el-steps>
</template>

<script>
export default {
  name: 'Steps',
  props: {
    activeStep: { type: Number, default: () => 0 },
    stepList: { type: Array, default: () => [] },
    calssName: { type: String, default: '' }
  },
  data() {
    return {

    }
  }
}
</script>

<style lang="scss" scoped>
.steps-title-container {
  // background-color: #DEE3EA;
  overflow: hidden;
  height: 26px;
  padding: 0;
  margin: 20px 0;
  border-radius: 0; // 覆盖自带的4px
  >>>.el-step {
    height: 26px;
  }
  >>>.el-step__head {
    display: none; // 覆盖icon的显示
  }
  >>>.el-step__main {
    height: 100%;
  }

  // title文本居中
  >>>.el-step__main .el-step__title {
    line-height: 26px;
    text-align: center;
    width: 100%;
    max-width: 100%; // 覆盖自带的50%
    color: #595F69;
    font-weight: normal; // 覆盖700
  }

  /** 右箭头-border方式 */
  >>>.el-step__main .el-step__arrow {
    // justify-content: flex-end;
    // content: "";
    // border: 2px solid #fff;
    // border-bottom: none;
    // border-left: none;
    // background-color: #DEE3EA;
    // height: 21px;
    // width: 21px;
    // position: absolute;
    // display: block;
    // top: 3px;
    // right: -11px;
    // z-index: 10;
    // transform: rotate(45deg);
    &::before, &::after {
      content: none; // 覆盖原来的箭头
    }
  }
   /** 右箭头-border方式  end */

  /** 箭头-裁剪方式 */
  >>>.el-steps {
    display: flex;
  }
  >>>.el-step {
    clip-path: polygon(0px 0%,calc(100% - 13px) 0px,100% 50%,calc(100% - 13px) 100%,0 100%,13px 50%);
    -webkit-clip-path: polygon(0px 0%,calc(100% - 13px) 0px,100% 50%,calc(100% - 13px) 100%,0 100%,13px 50%);
    background-color: #DEE3EA;
    flex: 1; // 与每个step之间-10px的距离互补

    &:last-child {
      clip-path: polygon(0px 0%,100% 0px,100% 100%,0 100%, 13px 50%);
      -webkit-clip-path: polygon(0px 0%,100% 0px,100% 100%,0 100%, 13px 50%);
    }
    &:first-child {
      clip-path: polygon(0px 0%,calc(100% - 13px) 0px,100% 50%,calc(100% - 13px) 100%,0 100%);
      -webkit-clip-path: polygon(0px 0%,calc(100% - 13px) 0px,100% 50%,calc(100% - 13px) 100%,0 100%);
    }
  }
  >>>.el-step + .el-step {
    margin-left: -10px;
  }
  /** 箭头-裁剪方式 end */

  // 已完成 | 当前进行的步骤条状态
  >>>.el-step[is-finished],
  >>>.el-step[is-finished] .el-step__arrow,
  >>>.el-step[active-step],
  >>>.el-step[active-step] .el-step__arrow {
    background-color: #3890FF;
  }
  >>>.el-step[is-finished] .el-step__title,
  >>>.el-step[active-step] .el-step__title {
    color: #fff;
  }
}
</style>
