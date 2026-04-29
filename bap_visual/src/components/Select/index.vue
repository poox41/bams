<!--
 * @Description  : 全局 ns 筛选器
 * @Author       : luqing
 * @Date         : 2021-01-07 13:49:31
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-08-20 13:53:48
-->
<template>
  <div>
    <span v-show="haveLabelText" :class="spanClass" class="label">{{ labelText }}</span>
    <el-select
      v-model="myValue"
      v-loading="loading"
      :element-loading-spinner="loadingConfig.icon"
      :clearable="clearable"
      :style="{ width: width }"
      :size="size"
      :multiple="multiple"
      :disabled="disabled"
      :placeholder="placeholder"
      @change="selectChange"
    >
      <el-option
        v-for="(item, index) in list"
        :key="index"
        :label=" item[nodeLabel] || item"
        :value=" item[nodeValue] || item"
        :disabled="item.disabled !== undefined && !!item.disabled ? item.disabled : false"
      >
      </el-option>
    </el-select>
  </div>

</template>

<script>
export default {
  name: 'Select',
  props: {
    spanClass: { type: String, default: 'label-width60' },
    labelText: {
      type: String,
      default: '命名空间'
    },
    placeholder: {
      type: String,
      default: '选择命名空间'
    },
    list: {
      type: Array,
      default: null
    },
    haveLabelText: {
      type: Boolean,
      default: false
    },
    clearable: {
      type: Boolean,
      default: true
    },
    width: {
      type: String,
      default: '200px'
    },
    size: {
      type: String,
      default: 'medium'
    },
    disabled: {
      type: Boolean,
      default: false
    },
    multiple: {
      type: Boolean,
      default: false
    },
    value: {
      type: [String, Array, Number],
      default: ''
    },
    // select渲染项
    option: {
      type: Object,
      default: () => ({ label: 'value', value: 'name' })
    },
    loading: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      myValue: ''
    }
  },
  computed: {
    nodeLabel() {
      return this.option.label
    },
    nodeValue() {
      return this.option.value
    }
  },
  watch: {
    value: {
      immediate: true,
      handler(newV) {
        this.myValue = newV
      }
    }
    // myValue: {
    //   immediate: true,
    //   handler(newVal, oldVal) {
    //     this.$emit('change', newVal)
    //   }
    // }
  },
  methods: {
    selectChange(val) {
      this.$emit('change', val)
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

