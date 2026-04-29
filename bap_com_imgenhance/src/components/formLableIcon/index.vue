<!--
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2021-05-17 17:30:19
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-05-17 17:33:02
-->

<template>
  <el-tooltip
    :content="message"
    :effect="effect"
    :placement="placement"
  >
    <img :src="infoIMG" alt="info" class="label-icon">
  </el-tooltip>
</template>

<script>
import infoIMG from '@/assets/icon/info.png'

export default {
  name: 'FormLableIcon',
  props: {
    message: { type: String, default: () => '' },
    effect: { type: String, default: () => 'dark' },
    placement: { type: String, default: () => 'top' }
  },
  data() {
    return {
      infoIMG
    }
  }
}
</script>

<style lang="scss" scoped>
.label-icon {
  position: relative;
  top: 3px;
}
</style>
