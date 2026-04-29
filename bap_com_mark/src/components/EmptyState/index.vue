<!--
 * @Author: gezuxia
 * @Descripttion:空数据的占位符
 * @Date: 2019-09-04 15:16:00
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-02-05 15:00:59
 -->
<template>
  <el-col class="empty-state-content" :class="mini ? 'mini' : ''">
    <!-- <section class="icon-container">
      <svg-icon icon-class="education" class="not-found" />
    </section> -->
    <section class="text-container">
      <span class="empty-state-text">{{ title }}</span>
    </section>
  </el-col>
</template>

<script>

export default {
  name: 'EmptyState',
  props: {
    title: { type: String, default: '暂无数据' },
    mini: { type: Boolean, default: false }
  }
}
</script>

<style lang="scss" scoped>
  .empty-state-content {
    text-align: center;
    padding: 30px 0;
    height: 100%;

    .icon-container {
      display: flex;
      justify-content: center;
      align-items: center;
      margin-bottom: 1em;

      .not-found {
        display: block;
        width: 10em;
        height: 10em;
        color: #ccc;
      }
    }

    .text-container {
      .empty-state-text {
        display: block;
        font-size: 28px;
        font-weight: 480;
        color: #9BA3AF;
      }
    }
  }
  .empty-state-content.mini{
    padding:15px;
    .text-container {
      .empty-state-text {
        font-size: 14px;
        font-weight: normal;
      }
    }
  }
</style>
