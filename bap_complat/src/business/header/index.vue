<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-09-24 10:46:21
 * @LastEditors: lym
 * @LastEditTime: 2024-08-21 16:59:21
-->
<template>
  <div class="app-header" :style="{...calcHeaderStyle}">
    <div class="header-logo">
      <img :src="autoStyle.logo" :style="{ ...calcLogo }">
      <div class="title">
        {{ autoStyle.platform_name }}
      </div>
    </div>

    <span class="language-change" @click="changeLanguage">{{ currentLang }}</span>
    <div class="header-user">
      <span class="userName">{{ username }}</span>
    </div>
  </div>
</template>

<script>
import { mapGetters } from 'vuex'
import { _localStorage } from '@/plugins/storage'
import { initGlobalState } from 'qiankun'
export default {
  name: 'Header',
  props: {
    space: { type: Object, default: () => ({}) },
    userInfo: { type: Object, default: () => ({}) }
  },
  data() {
    return {
      spaceName: 'daocloud',
      isActive: '',
      title: '发电装备质量智能分析平台',
      username: _localStorage.userName
    }
  },
  computed: {
    ...mapGetters('user', ['autoStyle']),
    calcHeaderStyle() {
      let headStyle = { '--header-bg-color': this.autoStyle.header_color }
      if (this.autoStyle.platform_name === 'DaoCloud AI Platform') {
        headStyle = {
          ...headStyle
          // padding: '0 0 20px 0'
        }
      }
      return headStyle
    },
    // logo样式
    calcLogo() {
      let logoStyle = {}
      if (this.autoStyle.platform_name === 'DaoCloud AI Platform') {
        logoStyle = {
          // marginTop: '9px'
          marginRight: '10px'
        }
      }
      return logoStyle
    },
    currentLang() {
      return this.$i18n.locale === 'zh-CN' ? '中' : 'English'
    }
  },

  watch: {
    space: {
      immediate: true,
      handler(space) {
        this.spaceName = space.name
      }
    },
    activeName: {
      immediate: true,
      handler(str) {
        this.isActive = str
      }
    }
  },
  methods: {
    changeLanguage() {
      this.$i18n.locale = this.$i18n.locale === 'zh-CN' ? 'en-US' : 'zh-CN'
      localStorage.setItem('language', this.$i18n.locale)
      const state = {
        language: this.$i18n.locale
      }
      const actions = initGlobalState(state)
      actions.setGlobalState(state)
      actions.offGlobalStateChange()
    }
  }
}
</script>

<style lang="scss" scoped>
.app-header {
  width: 100vw;
  height: 48px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  box-sizing: border-box;
  background-color: var(--header-bg-color);
  .header-logo {
    width: 100%;
    img {
        height: 24px;
        float: left;
        margin-top: 3px;
        margin-right: 10px;
      }
      .title {
        height: 20px;
        height: 20px;
        line-height: 20px;
        font-size: 14px;
        margin-top: 5px;
        color: #fff;
        overflow: hidden;
      }
  }
  .language-change {
    color:#fff;
    margin-right: 10px;
    font-size: 14px;
    cursor: pointer;
  }
  .header-user {
    font-size: 14px;
    color: #ccd1d9;
    padding-left: 10px;
    border-left: 1px solid #595f69;
  }
}
</style>
