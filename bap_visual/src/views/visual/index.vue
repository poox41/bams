<template>
  <div class="wrap">
    <aside id="dag-stencil" class="panel-left">
      <StencilTree v-if="enabled"></StencilTree>
    </aside>
    <main class="panel-center">
      <div class="tool-bar">
        <ToolBar v-if="enabled" :project-data="projectData" :canvas-status="canvasStatus" :canvas-info="canvasInfo" @changeStatus="changeStatus" @saveStrategy="handleSaveDag"></ToolBar>
      </div>
      <div class="x6-graph-box">
        <div id="x6-graph-container" class="x6-graph-container"></div>
      </div>
    </main>
    <aside class="panel-right">
      <header class="base-header-title">{{ title }}</header>
      <div v-if="enabled" class="right-content">
        <EditConditionForm v-if="currentSelect" ref="conditionForm" :graph="graph" :form-data="cellData" @updateCellData="setNodeInfo"></EditConditionForm>
        <ProjectInfo v-else :project-data="projectData" />

      </div>
    </aside>
    <ContextMenu v-if="enabled"></ContextMenu>
  </div>
</template>

<script>
import DagGraph from './graph'
// import { commonEdage, commonPortsGroups } from "./const/config";
import ToolBar from './components/ToolBar'
import ContextMenu from './components/ContextMenu'
import EditConditionForm from './components/EditConditionForm'
import ProjectInfo from './components/EditConditionForm/projectInfo'
import StencilTree from './components/StencilTree'
import {
  getProjectInfo,
  getCanvasInfo,
  getMenu,
  saveCanvasInfo,
  getComponentsInfo,
  stop,
  cancel,
  exit
} from '@/api/flow.service'

import { _localStorage } from '@/plugins/storage'
let graph = null
export default {
  name: 'EditorDag',
  components: {
    StencilTree,
    ToolBar,
    ContextMenu,
    EditConditionForm,
    ProjectInfo
  },
  data() {
    return {
      enabled: false,
      activeName: 'nodeData',
      currentSelect: null, // none、edge、pipeline、fork
      currentCell: null,
      cellData: {},
      canvasInfo: {},
      graphData: null,
      graph: null,
      projectData: {},
      algorithm_id: _localStorage.algorithm_id,
      spaceId: _localStorage.space_id,
      nodeStatusList: {},
      timer: null,
      canvasStatus: ''
    }
  },
  computed: {
    title() {
      return this.currentSelect ? '组件信息' : '项目详情'
    }
  },
  mounted() {
    this.initProjectInfo()
    this.initDagGraph()
    getMenu()
  },
  beforeDestroy() {
    DagGraph.destroy()
  },
  methods: {
    // 初始化x6图编辑引擎
    async initDagGraph() {
      graph = DagGraph.init('#x6-graph-container')
      this.graph = graph
      this.enabled = true
      this.initClickEvent()
      this.getCanvas()
    },
    // 获取画布详情
    async getCanvas() {
      this.currentSelect = null
      const DagData = await getCanvasInfo(this.spaceId, this.algorithm_id)
      console.log(DagData, 7766)
      this.canvasInfo = DagData.data.data
      this.$store.commit('flow/setCanvasInfo', this.canvasInfo)
      this.$store.commit('flow/setRunStatus', this.canvasInfo.run_status)
      const list = DagGraph.parse(DagData.data.data.canvas_data)
      // // 装载流程图数据
      console.log(this.canvasInfo.run_status, 2222222222222)
      DagGraph.initGraphShape(list)
      if (this.canvasInfo.run_status && this.canvasInfo.run_status !== 'READY') {
        this.getComponentsStatus()
      }
    },
    // 初始化开始节点
    initGraphStart() {
      graph.clearCells()
      graph.center() // 内容居中
      graph.zoomTo(1) // 缩放比例
      const start_node = graph.createNode({
        shape: 'start',
        x: 100,
        y: 300
      })
      graph.addNode(start_node)
    },
    // 检查任务状态
    async checkStatus(status) {
      this.canvasStatus = status

      if (status === 'WAITING' || status === 'CREATING' || status === 'PENDING' || status === 'RUNNING') {
        // this.getComponentsStatus()
        this.timer = setInterval(() => {
          this.getComponentsStatus()
        }, 2000)
      } else if (status === 'SUCCESS') {
        this.$message({
          type: 'success',
          message: '训练成功，请去模型训练中心查看训练结果'
        })
      }
    },
    // 轮询组件运行状态
    async getComponentsStatus() {
      // const status
      // if (!status) return
      // status.forEach((item) => {
      //   const { id, status } = item
      //   console.log(item, 888)
      //   const node = graph.getCellById(id)
      //   const data = node.getData()
      //   node.setData({
      //     ...data,
      //     status: status
      //   })
      // })
      // setTimeout(() => {
      //   this.showNodeStatus(statusList)
      // }, 2000)
      const data = await getComponentsInfo(this.spaceId, this.algorithm_id, this.canvasInfo.id)
      this.nodeStatusList = data.data.data || {}
      this.$store.commit('flow/setRunStatus', this.nodeStatusList.run_status)
      console.log(this.nodeStatusList, 99)
      clearInterval(this.timer)
      this.checkStatus(this.nodeStatusList.run_status)
      this.initnNodeStatus(this.nodeStatusList.logs)
    },
    // 初始化节点状态
    initnNodeStatus(logs = '') {
      const status = logs
      const nodes = graph.getNodes()
      nodes.forEach((item) => {
        let temp = status ? 'default' : ''
        if (status[item.id]) {
          temp = status[item.id]
        }
        const data = item.getData()
        console.log(item, 66666)
        item.setData({
          ...data,
          com_status: temp
        })
      })
    },
    // 初始化点击事件
    async initClickEvent() {
      graph.on('blank:click', async () => {
        if (this.currentCell !== null) {
          this.clearData()
        }
      })
      graph.on('cell:click', ({ cell }) => {
        const isNode = cell.isNode()
        this.clearData()
        if (isNode) {
          this.getNodeInfo(cell)
        }
      })
    },
    // 获取项目详情
    async initProjectInfo() {
      const info = await getProjectInfo(this.spaceId, this.algorithm_id)
      this.projectData = info.data.data
      console.log(this.projectData, 89898)
    },
    // 获取被选中节点的数据
    getNodeInfo(cell) {
      this.currentSelect = cell.getData()
      this.currentCell = cell
      Object.assign(this.cellData, cell.getData())
      this.cellData = Object.assign({}, this.cellData, cell.getData())
      this.currentCell.once('change:*', ({ isNew, cell }) => {
        if (!graph.hasCell(cell)) {
          this.currentSelect = null
          return
        }
        this.cellData = Object.assign({}, this.cellData, cell.getData())
      })
    },
    // 切换状态
    async changeStatus(code) {
      const url = {
        stop,
        cancel,
        exit
      }
      await url[code](this.spaceId, this.algorithm_id, this.canvasInfo.id)
      // 更新状态
      const DagData = await getCanvasInfo(this.spaceId, this.algorithm_id)
      this.canvasInfo = DagData.data.data
      this.checkStatus(this.canvasInfo.run_status)
      this.initnNodeStatus()
      this.$store.commit('flow/setRunStatus', this.canvasInfo.run_status)
    },
    // 清空选中节点数据
    clearData() {
      const data = this.$options.data()
      this.currentCell = null
      this.currentSelect = null
      this.cellData = data.cellData
    },
    // 设置当前选中节点的数据
    setNodeInfo(val) {
      this.cellData = val
      const options = {
        overwrite: true
      }
      // 只有name变动才触发重绘
      if (this.currentCell.getData().name === val.name) {
        options.silent = true
      }
      this.currentCell.setData(this.cellData, options)
    },
    // 保存dag图数据
    async handleSaveDag(v) {
      // 如果打开了组件详情，就先走表单校验，否则直接遍历run_params，其中required为true && value是空的需要警告
      // 采集表单校验信息
      if (this.$refs.conditionForm) {
        await this.$refs.conditionForm.getFormValid()
      }
      this.graphData = graph.toJSON()
      try {
        const list = DagGraph.compile(this.graphData)
        console.log(list, 'list')
        const data = {
          name: this.projectData.name, // 画布名称
          to_train: !!v, // 是否去训练  默认: false
          canvas_data: list,
          ...v
        }
        await saveCanvasInfo(this.spaceId, this.algorithm_id, data)
        this.$message({
          type: 'success',
          message: '保存成功'
        })

        graph.clearCells()
        graph.center() // 内容居中
        this.getCanvas()
      } catch (err) {
        this.$message({
          type: 'warning',
          message: err.message
        })
      }
    }
  }
}
</script>

<style lang="scss">
@import './index.scss';
</style>
