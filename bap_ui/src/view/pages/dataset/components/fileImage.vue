<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-01-11 10:37:29
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-26 14:51:19
-->
<template>
  <div class="imgs" @click="selfClick" :style="calcTouch">
    <el-image :src="src" lazy class="el_image" @click="checkImg">
      <div slot="error" class="image-slot" @click="checkImg">
        <i class="newiconfont" :class="thumbnail"></i>
      </div>
    </el-image>
    <el-tooltip effect="dark" :content="tip" placement="top-start">
      <span class="img_name">{{tip}}</span>
    </el-tooltip>
    <el-image-viewwer v-if="showViewer" :on-close="closeViewer" :url-list="srcList" ref="viewer" />
  </div>
</template>
<script>
import Vue from 'vue';
import tools from '@/tools';

import ElImageViewwer from 'element-ui/packages/image/src/image-viewer.vue';

export default {
  props: {
    src: String, // 预览图url
    tip: String, // 图片名称
    urlList: { // 原数据数组
      type: Array,
      default: () => []
    },
    preView: { // 是否开启预览
      type: Boolean,
      default: true
    },
    isCanClick: { // 是否开启点击
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      showViewer: false
    };
  },
  components: {
    ElImageViewwer,
  },
  created() {
    this.$_unitFile = Vue.filter('file_icon');
  },
  computed: {
    baseUrl() {
      if (window.location.hostname === 'localhost') {
        return process.env.VUE_APP_API_URL;
      }
      const localNetPath = tools.utils.getLocalNetPath();
      const origin = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin; // eslint-disable-line
      return origin;
    },

    thumbnail() {
      const type = this.src.split('.')[1];
      return this.$_unitFile(type);
    },
    srcList() {
      return this.urlList.map(item => `${this.baseUrl}${item.file_url}`);
      // return this.urlList.map(item => (this.isImg(item.file_url) ? `${this.baseUrl}${item.file_url}` : ''));
    },
    calcTouch() {
      return this.isCanClick ? { cursor: 'pointer' } : {};
    }
  },
  methods: {
    closeViewer() {
      this.showViewer = false;
    },
    checkImg() {
      if (!this.preView) return;
      this.showViewer = true;
      this.$nextTick(() => {
        const i = this.urlList.findIndex(item => item.thumbnail_url && this.src.includes(item.thumbnail_url));
        if (i > -1) {
          this.$refs.viewer.index = i;
        }

      });

    },
    isImg(url) {
      if (!url) return false;
      const imgExt = ['png', 'jpg', 'jpeg', 'bmp', 'tif', 'gif'];
      return imgExt.includes(url.split('.')[1]);
    },
    // 点击事件
    selfClick() {
      if (this.isCanClick) {
        this.$emit('clickImage', this.tip);
      }
    }
  }
};
</script>
<style scoped lang="scss">
.imgs {
  margin-right: 20px;
  width: 160px;
  margin-bottom: 30px;
  .el_image {
    width: 160px;
    height: 120px;
    border: 1px solid #d7d7d7;
    /deep/ .image-slot {
      height: 100%;
      display: flex;
      justify-content: center;
      align-items: center;
      .newiconfont {
        font-size: 48px;
        color: rgba(0, 0, 0, 0.1);
      }
    }
  }
  .img_name {
    display: inline-block;
    text-align: center;
    width: 100%;
    margin-top: 10px;
    white-space: nowrap;
    text-overflow: ellipsis;
    overflow: hidden;
  }
  .file {
    width: 160px;
    height: 120px;
    border: 1px solid #d7d7d7;
  }
  /deep/ .el-image-viewer__close {
    top: 40px;
    right: 40px;
    width: 40px;
    height: 40px;
    font-size: 24px;
    color: #fff;
    background-color: #606266;
    .el-icon-circle-close {
      &::before {
        content: '\E6DB';
      }
    }
  }
}
</style>
