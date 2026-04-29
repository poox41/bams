<!--
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2020-12-28 11:18:12
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-04-14 15:21:45
-->
<template>
  <div class="menu-nav">
    <div class="nav-top">
      <div v-if="showBackOrg" class="nt-btns">
        <router-link to="/organization"><i class="el-icon-arrow-left" /></router-link>
      </div>
      <div class="nt-btns">我的团队</div>
      <div v-if="showAddOrg" class="nt-btns btn-addOrg">
        <el-button icon="el-icon-plus" @click="showAddOrgDialog" />
      </div>
    </div>
    <div v-if="showBackOrg" class="nav-center">
      <el-select value="">
        <el-option value="" />
      </el-select>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      showBackOrg: false,
      showAddOrg: true
    }
  },
  mounted() {
    const res = this.$route.path.indexOf('project') !== -1
    this.showOrgConrolLinks(res)
  },
  methods: {
    // 显示返回团队按钮或添加团队按钮
    showOrgConrolLinks(value) {
      this.showBackOrg = value
      this.showAddOrg = !value
    },
    showAddOrgDialog() {
      this.$emit('showAddOrgDialog', true)
    }
  }
}
</script>
