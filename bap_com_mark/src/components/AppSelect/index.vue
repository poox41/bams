<!--
 * @Author: LuqingWang
 * @since: 2020-07-02 18:04:47
 * @lastTime: 2020-07-07 14:31:11
 * @FilePath: /service-mesh/src/components/AppSelect/index.vue
 * @message:
-->

<template>
  <div class="select-wrap m-r-20">
    <span class="select-label label label-width30">应用</span>
    <el-select v-model="appNameValue" clearable placeholder="选择应用">
      <el-option
        v-for="item in appList"
        :key="item"
        :label="item"
        :value="item"
      >
      </el-option>
    </el-select>
  </div>

</template>

<script>
export default {
  name: 'AppSelect',
  props: {
    appList: {
      type: Array,
      default: null
    },
    appName: {
      type: String,
      default: ''
    }
  },
  computed: {
    appNameValue: {
      get () {
        return this.appName
      },
      set (val) {
        this.$emit('app-name-change', val)
        return val
      }
    }
  }
}
</script>

<style lang="scss" scoped>
//  select 清除icon
/deep/ .el-select {
  .el-select__caret {
    &.el-icon-circle-close {
      font-size: 20px;
    }
  }
}
.select-wrap {
  font-size: 14px;
  color:#333;
}
</style>

