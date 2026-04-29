<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 11:36:45
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-29 17:58:38
-->
<template>
  <div id="root" class="mainApp">
    <!-- TODO:用来区分父应用自己的正常路由还是应用路由 -->
    <!-- TODO:这里是普通路由如登陆404 -->
    <template v-if="!isChildApp && showA">
      <router-view />
    </template>
    <!-- TODO:这里是应用路由如home(父应用自己的)和子应用的路由 -->
    <template v-if="isChildApp">
      <layoutMain :loading="loading" :is-child-app="isChildApp" :content="content"></layoutMain>
    </template>
    <!-- <div v-if="!showA" :loading="loading"></div> -->
  </div>
</template>

<script>
import { _localStorage } from './plugins/storage'
import { mapMutations } from 'vuex'
import layoutMain from '@/components/main'
import { getALlSpaces } from '@/api/user'
import { first } from 'lodash'
// import { removeToken } from './utils'

export default {
  name: 'Framework',
  components: {
    'layoutMain': layoutMain
  },
  // TODO: 用来接受从render函数传递过来的内容
  props: {
    content: {
      default: '',
      type: String
    },
    loading: Boolean
  },
  data() {
    return {
      // TODO: 控制显示，mounted后为true
      showA: '',
      icoImage: require('./assets/images/decLogo.png'),
      headerLogoImage: require('./assets/images/new-logo.png')
    }
  },
  computed: {
    // TODO:根据meta.p判断是哪类路由，和template里的相结合来看
    isChildApp() {
      if (this.$route.meta.p !== true) {
        return true
      } else {
        return false
      }
    }
  },
  watch: {
    // TODO:当内容发生变化时，重新设置state里的对象内容,以前用这个做应用内容传递，现在改成了prop。具体用哪个仁者见仁智者见智
    content(value, oldValue) {
      this.setMicroAppHtml(value)
    },
    loading(value, oldValue) {
      this.setLoading(value)
    }
  },
  created() {
    // 获取主题配置
    this.getStyleOption()
    this.getALlSpaces()
  },
  mounted() {
    this.showA = true
    // window.wex.on('tokenEvent', (oj) => {
    //   if (oj === true) {
    //     removeToken()
    //     window.history.pushState({}, '登录', '/console-login')
    //   }
    // }, this)
  },
  methods: {
    ...mapMutations([
      'setMicroAppHtml',
      'setLoading'
    ]),
    ...mapMutations('user', [
      'setAutoStyle',
      'setSpaces',
      'setTenant',
      'setSpace'
    ]),
    // 主题获取
    getStyleOption() {
      const autoStyle = {
        platform_name: '发电装备质量智能分析平台',
        header_color: '#040D29',
        left_color: '#18243C',
        left_color_hover: '#2B6FFF',
        show_child_system: true,
        ico: this.icoImage,
        logo: this.headerLogoImage,
        loginLogo: this.loginLogoImage
      }
      const link = document.querySelector("link[rel*='icon']") || document.createElement('link')
      link.type = 'image/x-icon'
      link.rel = 'shortcut icon'
      link.href = autoStyle.ico
      document.getElementsByTagName('head')[0].appendChild(link)
      // style存储
      this.setAutoStyle(autoStyle)
    },
    goto(title, href) {
      // TODO:路由跳转函数
      window.history.pushState({}, title, href)
      // this.$router.push(op.key)
    },
    // TODO:getCaption函数这两个函数和架构无关，只是在实际业务场景中一般用得到，在这列一下。
    getCaption(url, parameter) {
      var index = url.lastIndexOf(parameter)
      url = url.substring(index + 1, url.length)
      return url
    },
    getALlSpaces() {
      getALlSpaces().then((res) => {
        const spacesList = res
        const list = spacesList.filter(item => item.spaces && item.spaces.length)
        // 当缓存中没有租户或者有租户但在最新接口中查不到时，重新设置第一项为默认租户
        if (!_localStorage.tenant || (_localStorage.tenant && !list.find(item => item.id === _localStorage.tenant.id))) {
          const tenant = first(list)
          _localStorage.tenant = tenant
          this.setTenant(tenant)
          // 当缓存中没有项目组或者有项目组但在最新接口中查不到时，重新设置第一项为默认项目组
          if (!_localStorage.space || (_localStorage.space && !tenant.spaces.find(item => item.id === _localStorage.space.id))) {
            const space = tenant ? first(tenant.spaces) : {}
            _localStorage.space = space
            this.setSpace(space)
          }
        }

        _localStorage.spaces = list
        this.setSpaces(list)

        this.loadingStatus = false
        window.history.pushState({}, '识别平台', '/dap')
      })
    }
  }
}
</script>

<style lang="scss">
html,
body {
  width: 100%;
  height: 100%;
  overflow: hidden;
  margin: 0;
  padding: 0;
}

#root {
  width: 100%;
  height: 100%;
}
</style>
