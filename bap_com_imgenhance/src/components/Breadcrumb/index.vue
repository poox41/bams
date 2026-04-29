<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-12 13:46:42
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-08-02 10:17:50
 -->
<template>
  <el-breadcrumb class="app-breadcrumb" separator-class="el-icon-arrow-right">
    <transition-group name="breadcrumb">
      <el-breadcrumb-item v-for="(item,index) in levelList" :key="item.path">
        <span v-if="item.redirect==='noRedirect'||index==levelList.length-1" class="no-redirect">
          {{ generateTitle(item.meta.title) }}
        </span>
        <a v-else @click.prevent="handleLink(item)">{{ generateTitle(item.meta.title) }}</a>
      </el-breadcrumb-item>
    </transition-group>
  </el-breadcrumb>
</template>

<script>
import { generateTitle, arrayUnique2 } from '@/utils/index'
import pathToRegexp from 'path-to-regexp'

export default {
  data() {
    return {
      levelList: null
    }
  },
  watch: {
    $route(route) {
      // if you go to the redirect page, do not update the breadcrumbs
      if (route.path.startsWith('/redirect/')) {
        return
      }
      this.getBreadcrumb()
    }
  },
  created() {
    this.getBreadcrumb()
  },
  methods: {
    generateTitle,
    getBreadcrumb() {
      // only show routes with meta.title
      // debugger
      const breadcrumbList = this.$route.fullPath.split('/')
      let ls = []
      breadcrumbList.splice(0, 1)
      // breadcrumbList.splice(breadcrumbList.length)
      // debugger
      let tmp = ''
      breadcrumbList.forEach((item, i) => {
        tmp = tmp + '/' + item
        if (this.$router.match(tmp).name) {
          ls.push(this.$router.match(tmp))
        }
      })

      ls = arrayUnique2(ls, 'path')
      // let matched = this.$route.matched.filter(item => item.meta && item.meta.title)
      // const first = matched[0]

      // if (!this.isDashboard(first)) {
      //   matched = [{
      //     path: '/dashboard',
      //     meta: { title: 'dashboard' }
      //   }].concat(matched)
      // }

      this.levelList = ls
    },
    isDashboard(route) {
      const name = route && route.name
      if (!name) {
        return false
      }
      return name.trim().toLocaleLowerCase() === 'Dashboard'.toLocaleLowerCase()
    },
    pathCompile(path) {
      // To solve this problem https://github.com/PanJiaChen/vue-element-admin/issues/561
      const { params } = this.$route
      var toPath = pathToRegexp.compile(path)
      return toPath(params)
    },
    handleLink(item) {
      const { redirect, path } = item
      if (redirect) {
        this.$router.push(redirect)
        return
      }
      this.$router.push(this.pathCompile(path))
    }
  }
}
</script>

<style lang="scss" scoped>
.app-breadcrumb.el-breadcrumb {
  font-size:13px;
  font-weight:400;
  line-height:40px;
  padding: 0 20px;
}
/deep/  .no-redirect {
    color: #333333;
    cursor: pointor;
  }
/deep/  .el-breadcrumb__inner a{
    color:#999999;
  }
/deep/ .el-breadcrumb__separator {
    color:#999999 ;
  }
</style>
