<template>
  <el-container class="main">
    <!--头部-->
    <el-header theme="dark">
      <!-- TODO:passheader里还有菜单逻辑。业务方重新实现就行 -->
      <PaasHeader :space="space" :spaces="spaces" :tenant="tenant"></PaasHeader>
    </el-header>
    <el-container>
      <!--内容区域-->
      <Content class="main-content-con">
        <el-container class="main-layout-con">
          <el-main class="content-wrapper">
            <!-- TODO:根据不同路由类型加载，现在用content是否为空即可 -->
            <template v-if="content===''">
              <!-- TODO:本体路由例如HOME -->
              <router-view />
            </template>
            <!-- <div id="router-view" v-html="content"></div> -->
            <template v-if="content!==''">
              <!-- TODO:用来承载子应用的容器 -->
              <div id="router-view" v-html="content"></div>
            </template>
          </el-main>
        </el-container>
      </Content>
    </el-container>
  </el-container>
</template>

<script>
import PaasHeader from '@/business/header/index'
import { mapGetters } from 'vuex'
// import { start } from 'qiankun'

export default {
  components: {
    PaasHeader
  },
  props: {
    show: {
      type: Boolean,
      default() {
        return true
      }
    },
    isChildApp: {
      type: Boolean,
      default() {
        return false
      }
    },
    content: {
      default: '',
      type: String
    }
  },
  data() {
    return {
      platForm: ''
    }
  },
  computed: {
    // ...mapState('paasUser', ['menu']),
    ...mapGetters('user', [
      'spaces',
      'tenant',
      'space'
    ]),
    // TODO:现在没用，但是如果需要判断应用是否子应用的情况下或许用得到，对应meta配置在routers文件
    isHome() {
      if (this.$route.meta.home === true) {
        return true
      } else {
        return false
      }
    }
  },
  mounted() {
    // this.platForm = window.localStorage.getItem('PLATFORM')
    // if (this.isFlow) {
    //   window.history.pushState({}, '可视化', '/visual/flow')
    // }

    // start({
    //   prefetch: true,
    //   jsSandbox: true,
    //   singular: true
    // })
  },

  methods: {

  }
}

</script>

<style lang="scss" scoped>
@import 'main';
.right-menu {
  float: right;
}
.nav-lang {
  line-height: 40px;
  color: white;
  cursor: pointer;
}
</style>
