<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-06-23 15:26:32
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-06-28 15:36:41
-->
<template>
  <div class="item-number-align">
    <div v-if="labelText" :style="alignStyle" class="label">{{ labelText }}</div>
    <el-input-number
      v-model="myValue"
      type="number"
      :controls="controls"
      :placeholder="placeholder"
      controls-position="right"
      :min="min"
      :max="max"
    ></el-input-number>
  </div>
</template>
<script>
export default {
  name: 'UnitInput',
  props: {
    value: {
      type: Number,
      default: 0
    },
    unit: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: ''
    },
    labelText: {
      type: String,
      default: ''
    },
    controlsPosition: {
      type: String,
      default: ''
    },
    max: {
      type: Number,
      default: 999999999999999999
    },
    min: {
      type: Number,
      default: 0
    },
    controls: {
      type: Boolean,
      default: false
    },
    alignStyle: {
      type: Object,
      default: () => ({})
    }
  },
  data() {
    return {
      myValue: ''
    }
  },
  watch: {
    value: {
      immediate: true,
      handler(newV) {
        this.myValue = newV
      }
    },
    myValue: {
      immediate: true,
      handler(newV) {
        this.$emit('input', newV)
      }
    }
  }
  // computed: {
  //   value: {
  //     get () {
  //       return this.parentValue
  //     },
  //     set (val) {
  //       this.$emit('change', val)
  //       return val
  //     }
  //   }
  // }
}
</script>
<style lang="scss" scoped>
.item-number-align{
  display: flex;
  align-items: center;
  /deep/ .el-input-number .el-input .el-input__inner {
    padding-left: 10px;
    text-align: left;
  }
}

</style>
