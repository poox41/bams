<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-06-23 09:30:28
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-10-20 17:06:31
-->
<template>
  <div :class="isColumn ? 'item-align-column' : 'item-align'">
    <div v-show="labelText" :style="alignStyle" :class="isColumn ? 'label-column' : 'label'">{{ labelText }}</div>
    <!-- v-only-number="{max, min}" -->
    <el-input
      v-model="myValue"
      v-only-number="{max, min}"
      :max="max"
      :min="min"
      type="number"
      :placeholder="placeholder"
      oninput="value=value.replace(/[^0-9]/g,'')"
      @change="OnChange"
    ><i v-if="unit" slot="suffix" style="line-height:32px;font-style:normal;margin-right:6px">{{ unit }}</i></el-input>
  </div>
</template>
<script>
export default {
  name: 'UnitInput',
  props: {
    value: {
      type: [String, Number],
      default: ''
    },
    // parentValue: {
    //   type: String,
    //   default: ''
    // },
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
    max: {
      type: Number,
      default: 999999999999999999
    },
    min: {
      type: Number,
      default: 0
    },
    alignStyle: {
      type: Object,
      default: () => ({})
    },
    // 期望返回类型
    expectType: {
      type: String,
      default: 'String'
    },
    // label与input显示形式
    isColumn: {
      type: Boolean,
      default: false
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
        this.myValue = this.expectType === 'String' || !newV ? newV : Number(newV)
      }
    },
    myValue: {
      immediate: true,
      handler(newV) {
        const returnResult = this.expectType === 'String' || !newV ? newV : Number(newV)
        this.$emit('input', returnResult)
      }
    }
  },
  methods: {
    OnChange (data) {
      this.myValue = data
      // 当修改了data的值然后马上获取这个dom元素的值，是不能获取到更新后的值，（延迟）
      // 需要使用$nextTick这个回调，让修改后的data值渲染更新到dom元素之后在获取，才能成功。
      this.$nextTick(async () => {
        const returnResult = this.expectType === 'String' || !data ? data : Number(data)
        this.$emit('change', returnResult)
      })
    }
  }
}
</script>
<style lang="scss" scoped>
.item-align{
  display: flex;
  align-items: center;
  .label {
    width: 180px;
    margin-right: 24px;
    text-align: right;
  }
}
.item-align-column {
  display: flex;
  flex-direction: column;
  .label-column {
    margin-bottom: 10px;
  }
}
</style>
