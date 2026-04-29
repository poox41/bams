<!--
 * @Author: zj.wang
 * @Date: 2019-09-09 09:39:46
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-04 15:38:07
 * @Description:
 -->
<template>
  <div id="app">
    <transition name="fade-transform" mode="out-in">
      <router-view v-if="isRouterAlice" />
      <!-- v-if="isRouterAlice"  -->
    </transition>
  </div>
</template>

<script>
// import { getStateFromSessionStorage, saveStateToSessionStorage } from '@/utils'
// import { getToken } from './utils/auth'
export default {
  name: 'App',
  provide () {
    return {
      reload: this.reload
    }
  },
  data () {
    return {
      isRouterAlice: true
    }
  },
  created () {
    // if (getStateFromSessionStorage()) {
    //   this.$store.replaceState(Object.assign({}, this.$store.state, JSON.parse(getStateFromSessionStorage())))
    // }
  },
  mounted () {
    // window.addEventListener('beforeunload', () => {
    //   this.saveState()
    // })
    // if (this.$storage.clusters === '[]') {
    //   this.$message({
    //     type: 'error',
    //     message: '无任何集群权限，请联系管理员授权',
    //     duration: '3000'
    //   })
    // }
  },
  methods: {
    // saveState () {
    //   if (getToken()) {
    //     // 保存state到sessionStorage
    //     // 重置socket
    //     saveStateToSessionStorage(JSON.stringify(this.$store.state))
    //   }
    // },
    reload () {
      this.isRouterAlice = false
      this.$nextTick(function () {
        this.isRouterAlice = true
      })
    }
  }
}
</script>
