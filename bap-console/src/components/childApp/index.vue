<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 15:49:50
 * @LastEditors: mayako
 * @LastEditTime: 2021-05-25 18:52:12
 -->
<template>
  <div class="childApp">
    <!--<router-view/>-->
    <div id="router-view" v-html="content"></div>
  </div>
</template>

<script>
export default {
  name: 'Index',
  props: {
    content: {
      default: '',
      type: String
    }
  },
  methods: {
    goto(title, href) {
      window.history.pushState({}, title, href)
    }
  }
}
</script>

<style scoped>

</style>
