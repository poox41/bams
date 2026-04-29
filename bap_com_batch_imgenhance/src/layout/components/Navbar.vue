<!--
 * @Author: zj.wang
 * @Date: 2019-09-05 16:45:13
 * @LastEditors  : luqing
 * @LastEditTime : 2020-09-25 18:18:40
 * @Description: 顶部导航
 -->
<template>
  <dx-header
    class="navbar"
    :class="{'havetips': haveTips}"
    :id-token="id_token"
    @logout="logoutHandler"
  ></dx-header>
</template>

<script>
const DxHeader = window.DxHeader.DxHeader
import { mapGetters, mapState } from 'vuex'
import NProgress from 'nprogress'
export default {
  components: {
    DxHeader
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
      id_token: this.$storage.id_token || ''
    }
  },
  computed: {
    displayedLang () {
      return this.langs[this.lang] || '中文'
    },
    lang () {
      return this.tmpLang
    },
    ...mapGetters([
      'sidebar',
      'avatar',
      'device',
      'name',
      'haveTips'
    ]),
    ...mapState('user', ['beans', 'userId'])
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
    switchLang (targetLang) {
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
    handleLangDropdownToggle (visible) {
      this.langDropdownVisible = visible
    },
    async logout () {
      // 退出
      NProgress.start()
      await this.$store.dispatch('user/logout')
      this.$router.push('/login?keep=1')
      NProgress.done()
    },
    async logoutHandler () {
      NProgress.start()
      await this.$store.dispatch('user/logout')
      this.$router.push('/login')
      NProgress.done()
    }
  }
}
</script>

<style lang="scss" scoped>
@import '~@/styles/variables';
@import './navbar.scss'
</style>
