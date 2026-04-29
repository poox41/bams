<template>
  <div :class="classObj" class="app-wrapper">
    <!-- 顶部通知 -->
    <el-alert
      v-show="haveTips"
      :closable="false"
      :title="tipsText || '这里是相关通知'"
      type="error"
      effect="dark"
    >
    </el-alert>
    <!-- 顶部导航 -->
    <navbar v-if="env_header === 'dx_header' && isDxHeader" />
    <navbarC v-else-if="env_header === 'self' || qiankun" />
    <!-- 如果没有header，则 main-noheader -->
    <main :class="(env_header === 'none'|| qiankun) ? 'main-noheader' : 'main-wrap'">
      <sidebar
        class="sidebar-container"
        :class="sidebarClassObj"
      />
      <div
        class="main-container"
        :class="mainCtnClassObj"
      >
        <app-main ref="mcontainer" />
      </div>
    </main>
  </div>
</template>

<script>
import { AppMain, Sidebar, NavbarC } from './components'
import { mapState } from 'vuex'
export default {
  name: 'Layout',
  components: {
    AppMain,
    Sidebar,
    Navbar: () => import('./components/Navbar'),
    NavbarC
    // Menu
  },
  data() {
    return {
      isDxHeader: false,
      env_header: this.$storage.env_header || ''

    }
  },
  computed: {
    ...mapState({
      sidebar: state => state.app.sidebar,
      device: state => state.app.device,
      showSettings: state => state.settings.showSettings,
      needTagsView: state => state.settings.tagsView,
      fixedHeader: state => state.settings.fixedHeader,
      haveTips: state => state.license.haveTips,
      tipsText: state => state.license.tipsText
    }),
    classObj() {
      return {}
    },
    sidebarClassObj() {
      const obj =
        {
          'sidebar-noheader': this.env_header === 'none',
          'havetips': this.haveTips
        }
      return obj
    },
    mainCtnClassObj() {
      const obj = {
        'main-noheader': this.env_header === 'none',
        'havetips': this.haveTips
      }
      return obj
    }
  },
  async created() {
    if (this.env_header === 'dx_header') {
      const that = this
      await window.System.import('DxHeader').then((m) => {
        window.DxHeader = m
        that.isDxHeader = true
        // reslove()
      })
    }
  }
}
</script>
<style lang="scss" scoped>
@import "~@/styles/mixin.scss";
@import "~@/styles/variables.scss";
/deep/ .el-alert {
  border-radius: 0;
  position: fixed;
  top: 0;
  padding: 8px 0;
  &__content {
    padding:0 10px;
  }
}
.app-wrapper {
  @include clearfix;
  position: relative;
  height: 100%;
  width: 100%;

  &.mobile.openSidebar {
    position: fixed;
    top: 0;
  }
}

.drawer-bg {
  background: #000;
  opacity: 0.3;
  width: 100%;
  top: 0;
  height: 100%;
  position: absolute;
  z-index: 999;
}

.fixed-header {
  position: fixed;
  top: 0;
  right: 0;
  z-index: 9;
  width: calc(100% - #{$sideBarWidth});
  transition: width 0.28s;
}

.hideSidebar .fixed-header {
  width: calc(100% - 54px);
}

.mobile .fixed-header {
  width: 100%;
}
</style>
