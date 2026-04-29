<template>
  <transition name="banner-fade">
    <div v-if="show" :class="['license-banner', bannerType]">
      <span>
        {{ message }}
        <el-button
          v-if="showRenew"
          size="mini"
          type="primary"
          style="margin-left:18px;"
          @click="onRenew"
        >去处理</el-button>
      </span>
    </div>
  </transition>
</template>

<script>
export default {
  name: 'LicenseBanner',
  props: {
    status: { type: String, default: '' }, // 'expired'|'nearly'|''
    days: { type: Number, default: 0 }
  },
  computed: {
    show() {
      return this.status === 'expired' || this.status === 'nearly';
    },
    bannerType() {
      return this.status === 'expired' ? 'banner-expired' : 'banner-nearly';
    },
    message() {
      if (this.status === 'expired') return '当前 License 已过期，请及时处理！';
      if (this.status === 'nearly') return `License 快到期，还剩 ${this.days} 天，请尽快续期！`;
      return '';
    },
    showRenew() {
      return this.status === 'expired' || this.status === 'nearly';
    }
  },
  methods: {
    onRenew() {
      this.$router.push({ name: 'LicenseInfo', params: { id: 123 } })
    }
  }
};
</script>

<style scoped>
.license-banner {
  width: 100vw;
  min-width: 1000px;
  text-align: center;
  padding: 10px 0 8px 0;
  font-size: 16px;
  font-weight: bold;
  z-index: 2002;
  position: fixed;
  top: 0;
  left: 0;
  box-shadow: 0 2px 8px #f1f3f7c7;
  transition: background 0.3s;
  letter-spacing: 1.5px;
}
.banner-expired {
  background: #ffeded;
  color: #d0021b;
  border-bottom: 2px solid #ff7875;
}
.banner-nearly {
  background: #fff4e6;
  color: #fa8c16;
  border-bottom: 2px solid #ffc069;
}
.banner-fade-enter-active,
.banner-fade-leave-active {
  transition: opacity .4s;
}
.banner-fade-enter, .banner-fade-leave-to {
  opacity: 0;
}
</style>
