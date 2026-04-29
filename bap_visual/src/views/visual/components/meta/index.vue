<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-01-06 10:18:01
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-25 18:11:41
-->
<template>
  <div class="com">
    <div class="content">
      <div class="ic">
        <i class="iconfont" :class="nodeData.icon_class || 'icon-suanfajiedian'"></i>
      </div>

      <div class="text">{{ nodeData.name }}</div>
    </div>

    <div class="status">
      <i :class="status"></i>
    </div>

  </div>
</template>

<script>
const map = {
  'default': 'iconfont icon-Right-circle',
  'SUCCESS': 'iconfont icon-Check-circle',
  'FAILED': 'iconfont icon-Close-circle',
  'STOP': 'iconfont icon-Close-circle',
  'RUNNING': 'el-icon-loading'
}
export default {
  name: 'Meta',
  inject: ['getGraph', 'getNode'],
  data() {
    return {
      nodeData: {}
    }
  },
  computed: {
    status() {
      return map[this.nodeData.com_status] || ''
    }
  },
  mounted() {
    const self = this
    const node = this.getNode()
    this.nodeData = node.getData()
    // 监听数据改变事件
    node.on('change:data', ({ current }) => {
      self.nodeData = current
    })
  },
  methods: {
    add() {
      const node = this.getNode()
      this.nodeData = node.getData()
      // node.setData({
      //   num: num + 1
      // })
    }
  }
}
</script>
<style scoped lang="scss">
.com {
  height: 100%;
  line-height: 50px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  .content {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 100%;
  }
  .ic {
    width: 40px;
    height: 40px;
    background: #e7efff;
    border-radius: 4px;
    margin: 5px 10px 5px 5px;
    display: flex;
    justify-content: center;
    align-items: center;
    i {
      color: #617dee;
      font-size: 26px;
    }
  }
  .text {
    color: #3e4144;
    font-size: 16px;
    flex: 1;
    white-space: nowrap;
    text-overflow: ellipsis;
    overflow: hidden;
    word-break: break-all;
  }
  .status {
    width: 36px;
    display: flex;
    justify-content: center;
    align-items: center;
    i {
      font-size: 16px;
    }
    .icon-Right-circle {
      color: #bfbfbf;
    }
    .icon-Check-circle {
      color: #52c41a;
    }
    .icon-Close-circle {
      color: #f5222d;
    }
  }
}
</style>
