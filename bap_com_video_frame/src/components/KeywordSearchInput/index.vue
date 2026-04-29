<!--
 * @Description  : search 服务搜索
 * @Author       : luqing
 * @Date         : 2021-01-07 13:49:31
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-09-24 09:51:04
-->
<template>
  <div>
    <el-input
      v-model="myValue"
      :placeholder="placeholder"
      @keyup.enter.native="enter"
      @input="inputChange"
    >
      <i slot="prefix" class="el-input__icon el-icon-search"></i>
    </el-input>
  </div>
</template>

<script>
export default {
  name: 'Search',
  props: {
    value: { type: String, default: '' },
    placeholder: { type: String, default: '' }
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
    }
    // v-model对应的值
    // myValue: {
    //   immediate: true,
    //   handler(newV, oldV) {
    //     // console.log('new:', newV, 'old:', oldV)
    //     this.$emit('input', newV)
    //     if (newV !== oldV && oldV !== undefined) {
    //     //
    //     /** fixed： 首次初始化页面时多次调用接口问题
    //        * 首次初始化：newV：''，  oldV：undefined；
    //        * 首次输入：  newV：'xx'，oldV: ''
    //        * 而清空输入框内容时：newV：''，oldV: 'xxx'
    //        *  */
    //       this.change()
    //     }
    //   }
    // }
  },
  methods: {
    inputChange() {
      this.$nextTick(() => {
        this.$emit('change', this.myValue)
      })
    },
    // input() {
    //   this.$nextTick(() => {
    //     this.$emit('input', this.myValue)
    //   })
    // },
    enter() {
      this.$nextTick(() => {
        this.$emit('change', this.myValue)
      })
    }
  }

}
</script>

<style lang="scss" scoped>
//  select 清除icon
>>>.el-select {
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

