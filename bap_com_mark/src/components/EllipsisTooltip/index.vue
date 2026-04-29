<!--
 * @Author: zj.wang
 * @Date: 2019-09-17 11:40:42
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-05-19 14:40:00
 * @Description: 字符过长显示省略号，并使用tooltip显示完整信息
 -->
<template>
  <!-- :disabled="disabledTip" -->
  <div class="tooltip-wrap" @mouseenter="visibilityChange($event)">
    <el-tooltip
      ref="tlp"
      :content="text"
      effect="dark"
      :disabled="!tooltipFlag"
      :placement="placement"
      class="tooltip"
    >
      <span class="tooltip-wrap"><span :class="className" class="text">{{ text }}</span></span>
    </el-tooltip>
  </div>

</template>

<script>
export default {
  name: 'EllipsisTooltip',
  props: {
    text: { type: String, default: '' }, // 字符内容
    placement: { type: String, default: 'top-start' },
    className: { type: String, default: 'text' } // class
  },
  data() {
    return {
      disabledTip: false,
      tooltipFlag: false
    }
  },
  methods: {
    // tooltip的可控
    visibilityChange(event) {
      const ev = event.target
      // const ev_height = ev.offsetHeight // 文本的实际高度--点击内容
      // const container_height = this.$refs.tlp.$el.parentNode.clientHeight // 文本容器高度
      console.log('tooltip:', this.$refs)
      const container_height = ev.offsetHeight // 文本的实际高度---点击容器块
      const text_height = this.$refs.tlp.$el.childNodes[0].offsetHeight // 文本容器高度
      // console.log('container_height', container_height, 'text_height', text_height)
      if (container_height < text_height) {
        // 实际内容width > 文本宽度width =》内容溢出
        this.tooltipFlag = true // NameIsIncludeWord ? true : !!false
      } else {
        // 否则为不溢出
        this.tooltipFlag = false
      }
    }
  }
}
</script>

<style lang="scss" scoped>
.tooltip {
  // display: inline-block;
  // display: -webkit-box;
  // -webkit-line-clamp: 1; // 解决tooltip箭头的显示位置始终在文本实际长度中间的问题
  // -webkit-box-orient: vertical;
  // overflow: hidden;
  // text-overflow: ellipsis;
}
span.text {
  white-space: initial;
}
</style>
