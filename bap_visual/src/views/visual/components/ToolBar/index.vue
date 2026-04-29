<template>
  <div class="bar">
    <div class="bar-item icon-list">
      <h3>{{ projectData.name }}</h3>
      <span class="sign">可视化开发</span>
    </div>
    <div class="bar-item btn-list">
      <div v-if="status" class="item">
        <span class="text">运行状态</span>
        <span class="content">
          <i class="iconfont icon-Dot-01 icon-running icon-item" :class="{'icon-warning': status === 'PENDING','icon-error': status === 'FAILED','icon-stop': status === 'STOP' || status === 'WAITING', 'icon-success': status === 'SUCCESS'}"></i>
          {{ status | trainStatusFilter }}
        </span>
      </div>
      <div v-if="manage">
        <el-button v-if="status ==='PENDING' || status ==='RUNNING' || status ==='CREATING'" class="btn-save" type="primary" @click="triggerTrain('stop')">终止训练</el-button>
        <el-button v-if="status === 'WAITING'" class="btn-save" type="primary" @click="triggerTrain('cancel')">取消排队</el-button>
        <el-button v-if="status==='STOP' || status==='CANCEL' || status==='SUCCESS' || status==='FAILED'" class="btn-save" type="primary" @click="triggerTrain('exit')">退出训练</el-button>
        <!-- <el-button class="btn-save" type="primary" @click="clear">清空</el-button> -->
        <el-button v-if="!status || status==='READY'" class="btn-save" type="primary" @click="handleSave">保存</el-button>
        <el-button v-if="!status || status==='READY'" class="btn-run" type="primary" @click="handleRun">保存并训练</el-button>
      </div>
    </div>
    <create-workbench ref="workbenchDialog" @create="createWorkbenchConfig">
    </create-workbench>
  </div>
</template>

<script>

import DagGraph from '../../graph'
import CreateWorkbench from './create-workbench.vue'
import { _localStorage } from '@/plugins/storage'
// import { DataUri } from '@antv/x6'
let graph = null
export default {
  name: 'ToolBar',
  components: { CreateWorkbench },
  filters: {
    trainStatusFilter(value) {
      const type = {
        READY: '等待创建',
        WAITING: '任务排队中',
        PENDING: '调度失败',
        CREATING: '任务创建中',
        RUNNING: '任务运行中',
        STOP: '任务终止',
        CANCEL: '排队取消',
        SUCCESS: '任务完成',
        FAILED: '任务失败',
        DELETED: '任务已删除'
      }
      return type[value] || '-'
    }

  },
  props: {
    projectData: {
      type: Object,
      default: () => ({})
    },
    canvasInfo: {
      type: Object,
      default: () => ({})
    },
    canvasStatus: {
      type: String,
      default: ''
    }
  },
  data() {
    return {
      manage: _localStorage.manage
    }
  },
  computed: {
    // 任务状态
    status() {
      console.log(this.canvasStatus, 99876)
      return this.canvasStatus
    },
    nodeStatusList() {
      const graphData = graph.toJSON()
      const list = graphData.cells.filter(item => item.shape !== 'edge')
      return [
        [
          {
            id: list[0],
            status: 'running'
          },
          {
            id: list[1],
            status: 'default'
          }
        ],
        [
          {
            id: list[0],
            status: 'success'
          },
          {
            id: list[1],
            status: 'running'
          }
        ],
        [
          {
            id: list[0],
            status: 'success'
          },
          {
            id: list[1],
            status: 'failed'
          }
        ]
      ]
    }

  },
  mounted() {
    // setTimeout(() => {
    graph = DagGraph.graph
    // }, 200)
  },
  methods: {
    // 配置工作台
    createWorkbenchConfig(configure) {
      const newData = {
        configure
      }

      // this.showNodeStatus(this.nodeStatusList)
      console.log(newData)
      this.$emit('saveStrategy', newData)
    },
    async triggerTrain(code) {
      this.$emit('changeStatus', code)
    },
    clear() {
      graph.clearCells()
    },
    handleRun() {
      const data = graph.toJSON()
      if (!data.cells.length) {
        this.$message({
          type: 'warning',
          message: '请配置可视化流程后再进行训练'
        })
        return
      }
      this.$refs.workbenchDialog.show()
    },
    handleSave() {
      this.$emit('saveStrategy')
    },
    showNodeStatus(statusList) {
      const status = statusList.shift()
      if (!status) return
      status.forEach((item) => {
        const { id, status } = item
        console.log(item, 888)
        const node = graph.getCellById(id)
        const data = node.getData()
        node.setData({
          ...data,
          status: status
        })
      })
      setTimeout(() => {
        this.showNodeStatus(statusList)
      }, 2000)
    }
  }
}
</script>

<style lang="scss" scoped>
@import './index.scss';
</style>
