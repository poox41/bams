<!--
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2020-12-28 11:18:12
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-08-02 16:04:56
-->
<template>
  <div>
    <div v-show="show" class="micro-sidebox-backdrop" @click="handleHide"></div>
    <aside class="micro-sidebox" :style="show?`padding:${padding};width:${width};right:0`:`padding:${padding};width:${width};right:-${width}`">
      <div class="micro-sidebox-header">
        <div class="micro-sidebox-title">
          <span class="sidebox-title">{{ title }}</span>
          <!-- 标题备注 -->
          <slot name="titleDemo"></slot>
        </div>
        <div class="micro-sidebox-close" @click="handleHide">
          <img src="../../assets/cancel.png" alt="">
        </div>
      </div>
      <slot />
    </aside>
  </div>
</template>

<script>
export default {
  name: 'Sidebox',
  props: {
    show: {
      default: false
    },
    title: {
      default: ''
    },
    width: {
      default: '648px'
    },
    padding: {
      default: '0px 0px 0px'
    }
  },
  methods: {
    handleHide() {
      this.$emit('update:show', false)
    }
  }
}
</script>

<style lang="scss" scoped>
.micro-sidebox-backdrop{
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  right: 0;
  background-color: rgba(31, 33, 38, 0.3);
  z-index: 199;
}
.micro-sidebox{
  overflow-y: auto;
  will-change: right;
  transition:right .3s;
  position: fixed;
  right: 0;
  top: 0;
  bottom: 0;
  z-index: 2000;
  background-color: #fff;
  height: 100%;
  overflow: hidden;
}
.micro-sidebox-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 15px 20px;
  overflow: hidden;
  border-bottom: solid 1px #CCD1D9;
  .micro-sidebox-title {
    display: flex;
    align-items: center;
    // justify-content: flex-start;
    // float: left;
    font-size:16px;
    line-height: 16px;
    font-weight:bold;
    color:rgba(51,51,51,1);
  }
  .micro-sidebox-close {
    float: right;
  }
}
.micro-sidebox-close{
  cursor: pointer;
  img{
    width: 20px;
    height: 20px;
  }
}
</style>
