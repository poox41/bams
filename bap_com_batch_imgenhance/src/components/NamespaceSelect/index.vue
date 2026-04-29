<!--
 * @Author: LuqingWang
 * @since: 2020-07-02 18:04:47
 * @lastTime: 2020-07-07 12:02:55
 * @FilePath: /service-mesh/src/components/NamespaceSelect/index.vue
 * @message:
-->

<template>
  <div class="ns-select-wrap m-r-20">
    <span class="select-label label label-width60">命名空间</span>
    <el-select v-model="namespace" clearable placeholder="选择命名空间">
      <el-option
        v-for="(item, index) in namespaceList"
        :key="index"
        :label="item"
        :value="item"
      >
      </el-option>
    </el-select>
  </div>

</template>

<script>
export default {
  name: 'NSSelect',
  props: {
    namespaceList: {
      type: Array,
      default: null
    },
    namespaceValue: {
      type: String,
      default: ''
    }
  },
  computed: {
    namespace: {
      get () {
        return this.namespaceValue
      },
      set (val) {
        this.$emit('namespace-change', val)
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
.ns-select-wrap {
  font-size: 14px;
  color:#333;
}
</style>

