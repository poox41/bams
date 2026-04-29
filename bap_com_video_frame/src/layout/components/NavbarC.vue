<!--
 * @Author: zj.wang
 * @Date: 2019-09-05 16:45:13
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-09-15 17:27:48
 * @Description:
 -->
<template>

  <div
    v-show="!qiankun"
    class="navbar"
    :class="{'havetips': haveTips}"
  >
    <a class="logo-container" target="_blank">
      <img class="logo" src="@/assets/images/dao_logo@2x.png">
      <span class="logo-title">{{ $t('common.productTitle') }} Service Mesh</span>
    </a>
    <div class="right-menu">
      <!-- <el-dropdown class="avatar-container right-menu-item hover-effect" trigger="click">
        <div class="avatar-wrapper">
          <div class="avatar box-avatar" />
          <i class="el-icon-caret-bottom" />
        </div>
        <el-dropdown-menu slot="dropdown">
          <a target="_blank">
            <el-dropdown-item>用户信息</el-dropdown-item>
          </a>
          <el-dropdown-item divided>
            <span style="display:block;" @click="logout">登出</span>
          </el-dropdown-item>
        </el-dropdown-menu>
      </el-dropdown> -->
      <div class="nav-item">
        <el-dropdown class="right-menu-item hover-effect" trigger="click">
          <div class="username-wrapper">
            <span class="username">{{ userInfo.username }}</span>
            <svg-icon icon-class="down" />
          </div>
          <el-dropdown-menu slot="dropdown">
            <!-- <a target="_blank">
                <el-dropdown-item>用户信息</el-dropdown-item>
              </a> -->
            <el-dropdown-item divided>
              <span style="display:block;" @click="logout">登出</span>
            </el-dropdown-item>
          </el-dropdown-menu>
        </el-dropdown>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters, mapState } from 'vuex'
import NProgress from 'nprogress'
// import { DxHeader } from 'DxHeader'
export default {
  name: 'NavbarC',
  components: {
    // DxHeader
  },
  data () {
    return {
      scoreUrl: '',
      langDropdownVisible: true,
      tmpLang: '',
      langs: {
        'zh-CN': '中文',
        'en-US': 'English'
      },
      userInfo: JSON.parse(this.$storage.user) || {}
    }
  },
  computed: {
    displayedLang() {
      return this.langs[this.lang] || '中文'
    },
    lang() {
      return this.tmpLang
    },
    ...mapGetters([
      'sidebar',
      'device'
    ]),
    ...mapState({
      haveTips: state => state.license.haveTips,
      tipsText: state => state.license.tipsText
    })
  },
  mounted () {
    this.tmpLang = this.$storage.lang || 'zh-CN'
    this.scoreUrl = this.scoreUrl + this.iogToken
    if (window.wex) {
      window.wex.on('lang', (oj) => {
        this.tmpLang = oj
        this.$i18n.locale = oj
      }, this)
    }
  },
  methods: {
    toggleSideBar () {
      this.$store.dispatch('app/toggleSideBar')
    },
    switchLang(targetLang) {
      if (this.lang === targetLang) return
      this.$storage.lang = targetLang
      this.tmpLang = targetLang
      this.$i18n.locale = targetLang
      if (window.location.href.indexOf('lang') > 1) {
        this.$router.push(this.$route.path.replace(this.lang, targetLang))
        this.$i18n.locale = targetLang
      } else {
        // this.$router.replace({
        //   path: '/redirect' + this.$route.fullPath,
        //   query: {
        //     lang: targetLang
        //   }
        // })
        this.$i18n.locale = targetLang
        // this.$router.go(0)
      }
    },
    handleLangDropdownToggle(visible) {
      this.langDropdownVisible = visible
    },
    async logout () {
      // 退出
      NProgress.start()
      await this.$store.dispatch('user/logout')
      this.$router.push('/login?keep=1')
      NProgress.done()
    }
  }
}
</script>

<style lang="scss" scoped>
@import '~@/styles/variables';
@import './navbar.scss';
.nav-item{
  margin: 0;
  float: left;
  list-style: none;
  position: relative;
  cursor: pointer;
  line-height: 40px;
  margin-right: 24px;
  height: 40px;
}
.username-wrapper {
  color: #fff;
  .username {
    margin-right: 5px;
  }
}
.right-menu .nav-item:nth-last-child(1) {
  margin-right: 0;
}
</style>
