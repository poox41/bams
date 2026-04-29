<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-12 13:46:42
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-02-02 16:48:31
 -->
<template>
  <section class="app-main">
    <breadcrumb id="breadcrumb-container" class="nav-breadcrumb" />
    <transition name="fade-transform" mode="out-in">
      <keep-alive :include="cachedViews">
        <router-view :key="key" class="app-container" :class="{'app-container-has-tip': haveTips}" />
      </keep-alive>
    </transition>
  </section>
</template>

<script>
import Breadcrumb from '@/components/Breadcrumb'
import { mapState } from 'vuex'

export default {
  name: 'AppMain',
  components: {
    Breadcrumb
  },
  computed: {
    ...mapState({
      haveTips: state => state.license.haveTips
    }),
    cachedViews() {
      return this.$store.state.tagsView.cachedViews
    },
    key() {
      return this.$route.path
    }
  }
}
</script>

<style lang="scss" scoped>
.app-main {
  /* 40= navbar  40  */
  // min-height: calc(100vh - 56px);
  min-height: calc(100vh - 40px);
  width: 100%;
  position: relative;
  overflow: hidden;
  // border:1px solid #00f;
  transform: scale(1); // fixed: 内容页有position：fixed时，偏移闪烁问题
}

.fixed-header+.app-main {
  padding-top: 50px;
}

</style>

<style lang="scss">
// fix css style bug in open el-dialog
.el-popup-parent--hidden {
  .fixed-header {
    padding-right: 15px;
  }
}
</style>
