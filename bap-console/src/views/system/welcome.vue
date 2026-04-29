<template>
  <div class="console_welcome_wrapper">
    <div class="console_welcome_container">
      <div class="header">
        <span>Hi，{{ username }} 欢迎使用！</span>
      </div>
      <div class="content">
        <i :class="['iconfont', showIcon]"></i>
        <span class="prompt">未{{ promptText }}</span>
        <span class="tips"
          >您当前账户尚未{{ promptText }}，请先{{ promptText }}后重新登录</span
        >
        <br />
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters } from "vuex";
export default {
  data() {
    return {
      name: "name",
    };
  },
  computed: {
    ...mapGetters("user", ["tenant", "space", "username"]),
    promptText() {
      let str = "";
      const len = Object.keys(this.space).length;
      if (!this.tenant) {
        str = "绑定租户";
      } else if (!len) {
        str = "绑定项目组";
      }
      return str;
    },
    showIcon() {
      let str = "icon-xiangmuzu";
      const len = Object.keys(this.space).length;
      if (!this.tenant) {
        str = "icon-yonghujinyongbeifen";
      } else if (!len) {
        str = "icon-xiangmuzu";
      }
      return str;
    },
  },
};
</script>

<style lang="scss" scoped>
.console_welcome_wrapper {
  display: flex;
  align-content: center;
  justify-content: center;
  padding-top: 140px;

  .console_welcome_container {
    width: 960px;
    height: 400px;
    background: #ffffff;
    border-radius: 4px;
    border: 1px solid rgba(0, 0, 0, 0.1);

    .header {
      height: 88px;
      display: flex;
      align-items: center;
      padding-left: 60px;
      border-bottom: 1px solid #e5e5e5;

      span {
        font-size: 18px;
        font-family: PingFangSC-Medium, PingFang SC;
        font-weight: 500;
        color: #3d444f;
        line-height: 18px;
      }
    }

    .content {
      padding-top: 65px;
      padding-left: 62px;
      display: flex;
      flex-direction: column;

      i {
        font-size: 44px;
        color: #000000;
        opacity: 0.25;
      }

      .prompt {
        font-size: 16px;
        font-family: PingFangSC-Regular, PingFang SC;
        font-weight: 400;
        color: #3d444f;
        line-height: 18px;
        padding-top: 22px;
      }

      .tips {
        font-size: 14px;
        font-family: PingFangSC-Regular, PingFang SC;
        font-weight: 400;
        color: #9ba3af;
        line-height: 24px;
        padding-top: 10px;
      }
    }
  }
}
</style>