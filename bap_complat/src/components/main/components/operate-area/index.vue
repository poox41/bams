<!--
 * @Description: 操作组
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-04 17:18:47
 * @LastEditors: lym
 * @LastEditTime: 2024-08-19 17:34:25
-->
<template>
  <div class="task-btn-list">
    <div class="task-title">{{ taskName }}</div>
    <div class="task-btn">
      <el-button-group v-if="btnList.length">
        <!-- <el-button :type="active === 'mark' ? 'primary' : ''" icon="el-icon-arrow-left" @click="commonBtn('mark')">图像分类标注</el-button>
        <el-button :type="active === 'enhanced' ? 'primary' : ''" icon="el-icon-arrow-left" @click="commonBtn('enhanced')">图像增强</el-button> -->
        <el-button v-for="bthItem in btnList" :key="bthItem.tool_id" size="medium" :class="`iconfont btn-icon ${bthItem.icon}`" :type="active === bthItem.tool_id ? 'primary' : ''" @click="commonBtn(bthItem.tool_id)">&nbsp;{{ bthItem.tool_name }}</el-button>
      </el-button-group>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex'
export default {
  data() {
    return {
      // taskName: '',
      active: '',
      btnList: []
    }
  },
  computed: {
    ...mapGetters('user', ['toolsList', 'activeBtn', 'taskName'])
  },
  watch: {
    toolsList: function(newVal, oldVal) {
      this.btnList = newVal
    },
    activeBtn: function(newVal, oldVal) {
      this.active = newVal
      if (newVal === 't_img_enhancement') {
        window.history.pushState({}, '图像增强', '/enhance/image')
      }
      // else {
      //   window.history.pushState({}, '图像标注', '/mark/image-mark')
      // }
      this.goToPlatForm(newVal)
    }
  },
  methods: {
    commonBtn(tit) {
      this.active = tit
      this.goToPlatForm(tit)
    },
    // 组件跳转
    goToPlatForm(name) {
      switch (name) {
        case 't_img_enhancement':
          window.history.pushState({}, '图像增强', '/microservice/complat/enhance/image')
          break
        case 't_batch_img_enhancement':
          window.history.pushState({}, '批量图像增强', '/microservice/complat/batchenhance/image')
          break
        case 't_video_draw_frame':
          window.history.pushState({}, '视频抽帧', '/microservice/complat/videoframe/image')
          break
        default:
          window.history.pushState({}, '图像标注', '/microservice/complat/mark/image-mark')
      }
    }
  }
}
</script>
<style lang="scss" scoped>
.task-btn-list {
  height: 64px;
  padding-left: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #fff;
  position: relative;
  .task-title {
    position: absolute;
    left: 20px;
    top: 24px;
    font-size: 16px;
    color: #000000;
  }
  .btn-icon {
    margin-right: 4px;
  }
  /deep/ .el-button-group .el-button {
    height: 32px !important;
    line-height: 13px;
  }
}
</style>
