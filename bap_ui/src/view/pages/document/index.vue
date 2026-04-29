<!--
 * @Description: 开发者文档
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-04-12 17:30:04
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-10 14:00:40
-->
<template>
  <div class="iframe-container">
    <iframe width="100%" class="iframe-style" :src="urlImage"></iframe>
  </div>
</template>
<script>
import tools from '@/tools';

export default {
  computed: {
    urlImage() {
      if (window.location.hostname === 'localhost') {
        const api = '/test/v1/developer-standard.html';
        return `${api}`;
      }
      const localNetPath = tools.utils.getLocalNetPath();
      const origin = window.__POWERED_BY_QIANKUN__ ? `${localNetPath}/v1/developer-standard.html` : `${window.location.origin}/v1/developer-standard.html`; // eslint-disable-line
      return origin;
    }
  },
};
</script>
<style lang="scss" scoped>
.iframe-container {
  width: 100%;
  height: 100%;
}
.iframe-style {
  width: 100%;
  height:100%;
}
</style>
