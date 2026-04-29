<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-01-10 16:18:48
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-31 14:30:26
-->
<template>
  <div class="empty">
    <div class="content">
      <i class="newiconfont icon-File-search"></i>
      <p>{{text}}</p>
      <p>{{textMemo}}</p>
      <el-button size="small" type="primary" v-if="btnTxt" @click="btnClick">{{btnTxt}}</el-button>
    </div>

  </div>
</template>
<script>
export default {
  props: {
    text: { type: String, default: "" },
    textMemo: { type: String, default: "您可以通过点击左上方按钮创建" },
    btnTxt: { type: String, default: "" },
  },
  methods: {
    btnClick() {
      this.$emit('btnClick');
    }
  }
};
</script>
<style scoped lang="scss">
.empty {
  width: 100%;
  height: calc(100vh - 180px);
  display: flex;
  align-items: center;
  justify-content: center;
  .content {
    text-align: center;
    i {
      font-size: 40px;
      color: #000000;
      opacity: 0.15;
    }
    p:nth-of-type(1) {
      font-size: 16px;
      font-weight: 400;
      color: #3d444f;
      margin: 18px 0 10px;
    }
    p:nth-of-type(2) {
      font-size: 14px;
      font-weight: 400;
      color: #9ba3af;
      margin-bottom: 20px;
    }
  }
}
</style>
