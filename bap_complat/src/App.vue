<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 11:36:45
 * @LastEditors: lym
 * @LastEditTime: 2024-08-19 17:29:29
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
import { mapMutations } from 'vuex'
import layoutMain from '@/components/main'
// import { removeToken } from './utils'
import {
  getStyleOption,
  userLogin,
  getWorkspaceTools,
  getAnnotationDetail
} from '@/api/user'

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
    this.userLogin()
  },
  mounted() {
    this.showA = true
    // window.wex.on('tokenEvent', (oj) => {
    //   if (oj === true) {
    //     removeToken()
    //     // window.location.href = '/dsm-login'
    //     // window.history.pushState({}, '登录', '/dsm-login')
    //     // this.$router.push({ name: 'dsm-login' })
    //     window.history.pushState({}, '图像处理', '/enhance')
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
      'setUserInfo',
      'setToolsList',
      'setActiveBtn',
      'setTaskName'
    ]),
    // 登录鉴权
    userLogin() {
      const { username, spaceId, type, workspaceId, platForm, annotationId, file, origin, isCanManage, pipelineId, projectId, nameSpace } = this.$route.query
      const fileIdTemp = file || window.localStorage.getItem('FILE')
      // 说明是刷新进入的系统，取localStorage数据
      console.log(spaceId, platForm, 'platForm')
      if (!spaceId && platForm !== 't_visual') {
        // 重新获取工具栏
        this.getToolsList()
        return
      }
      const param = {
        username
      }
      window.localStorage.setItem('WORKSPACE_ID', workspaceId) // 工作台di
      window.localStorage.setItem('TASK_TYPE', type) // 任务类型，工作台or标注任务
      window.localStorage.setItem('SPACE_ID', spaceId)
      window.localStorage.setItem('PROJECT_ID', projectId)
      window.localStorage.setItem('NAME_SPACE', nameSpace)
      window.localStorage.setItem('PLATFORM', platForm) // 需要去往的处理平台
      window.localStorage.setItem('ANNOTATION_ID', annotationId) // 标注任务id
      window.localStorage.setItem('FILE', fileIdTemp) // 图片id
      window.localStorage.setItem('ORIGIN', origin) // dap平台origin,加载图片时使用
      window.localStorage.setItem('MANAGE', isCanManage) // 是否为管理权限
      window.localStorage.setItem('INFO', '') // info 初始
      window.localStorage.setItem('PIPELINE_ID', pipelineId) // 算法id
      window.localStorage.setItem('JSONDATA', '') // 图像增强增强数据源初始化
      userLogin(param).then(async (res) => {
        this.setUserInfo(res)
        window.localStorage.setItem('USER', JSON.stringify(res))
        // 获取标注任务详情
        platForm !== 't_visual' && annotationId !== 'workspace' ? await this.getAnnotationInfo(spaceId, annotationId) : ''
        // 工具栏获取
        this.getToolsList()
        // go to components platForm
        switch (platForm) {
          case 't_img_enhancement':
            window.history.pushState({}, '图像增强', '/microservice/complat/enhance/image')
            break
          case 't_visual':
            window.history.pushState({}, '可视化', '/microservice/complat/visual/flow')
            break
          case 't_batch_img_enhancement':
            window.history.pushState({}, '批量图像增强', '/microservice/complat/batchenhance/image')
            break
          case 't_video_draw_frame':
            window.history.pushState({}, '视频抽帧', '/microservice/complat/videoframe/image')
            break
          default:
            window.history.pushState({}, '图像标注', '/microservice/complat/mark/image-mark')
        }
      })
    },
    // 获取标注任务
    async getAnnotationInfo(spaceId, annotationId) {
      const res = await getAnnotationDetail(spaceId, annotationId)
      // 当前任务名称
      this.setTaskName(res.name)
      window.localStorage.setItem('INFO', JSON.stringify(res))
    },
    // 获取工作区工具栏
    getToolsList() {
      const workspaceId = window.localStorage.getItem('WORKSPACE_ID')
      const type = window.localStorage.getItem('TASK_TYPE')
      const spaceId = window.localStorage.getItem('SPACE_ID')
      const platForm = window.localStorage.getItem('PLATFORM')
      const info = window.localStorage.getItem('INFO')
      if (platForm === 't_visual') return
      // 当前任务名称
      if (info) {
        this.setTaskName(JSON.parse(info).name)
      }
      getWorkspaceTools(spaceId, workspaceId, type).then((res) => {
        this.setToolsList(res)
        // 当前组件
        this.setActiveBtn(platForm)
      })
    },
    // 主题获取
    getStyleOption() {
      getStyleOption().then((res) => {
        let autoStyle = {
          platform_name: '发电装备质量智能分析平台',
          header_color: '#040D29',
          left_color: '#18243C',
          left_color_hover: '#2B6FFF',
          show_child_system: true,
          ico: this.icoImage,
          logo: this.headerLogoImage,
          loginLogo: this.loginLogoImage
        }
        // 判断是否使用自定义的样式
        if (res.platform_name) {
          if (window.location.hostname === 'localhost') {
            const api = window.location.origin
            res.ico = `${api}${res.ico}`
            res.logo = `${api}${res.logo}`
            res.loginLogo = res.ico
          } else {
            res.ico = `${window.location.origin}${res.ico}`
            res.logo = `${window.location.origin}${res.logo}`
            res.loginLogo = res.ico
          }
          autoStyle = res
        }
        // title
        document.title = autoStyle.platform_name
        // ico
        const link = document.querySelector("link[rel*='icon']") || document.createElement('link')
        link.type = 'image/x-icon'
        link.rel = 'shortcut icon'
        link.href = autoStyle.ico
        document.getElementsByTagName('head')[0].appendChild(link)
        // style存储
        this.setAutoStyle(autoStyle)
      })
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
