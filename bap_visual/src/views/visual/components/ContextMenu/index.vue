<template>
  <div>

    <div v-show="isShow" id="x6-menu-wrap" class="x6-menu-wrap">
      <div class="x6-menu">
        <div v-show="type === 'node'" v-if="!disabled && manage" class="x6-menu-item">
          <el-button @click="named">重命名</el-button>
        </div>
        <div v-show="type === 'node'" v-if="canCopy && !disabled && manage" class="x6-menu-item">
          <el-button @click="copyNode">复制</el-button>
        </div>
        <div v-show="type === 'node'" v-if="hasLog" class="x6-menu-item">
          <el-button @click="checkLog">查看日志</el-button>
        </div>
        <div v-if="!disabled && manage" class="x6-menu-item">
          <el-button @click="deleteCell">删除</el-button>
        </div>
      </div>
    </div>
    <el-dialog title="重命名" :visible="dialogVisible" width="500px" class="dialog" center @close="onClose">
      <el-form ref="form" :model="form" label-width="80px">
        <el-form-item label="组件名称" prop="name" :rules="{ required: true, message:'请输入组件名称', trigger: 'change' }">
          <el-input v-model="form.name" size="small" maxlength="45"></el-input>
        </el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button size="small" plain @click="onClose">取 消</el-button>
        <el-button size="small" type="primary" @click="onSubmit">确 定</el-button>
      </div>
    </el-dialog>
    <el-drawer :visible.sync="drawer" direction="btt" :show-close="false" size="50%" @close="close">
      <i class="iconfont icon-Close" @click="drawer = false"></i>
      <el-tabs v-model="editableTabsValue" editable class="checkLogs" @edit="handleTabsEdit" @tab-click="changeTab">
        <el-tab-pane v-for="(item) in editableTabs" :key="item.id" :label="item.title" :name="item.id">
          <pre>{{ item.content }}</pre>
        </el-tab-pane>
      </el-tabs>
    </el-drawer>
  </div>
</template>

<script>
import DagGraph from '../../graph'
import { _localStorage } from '@/plugins/storage'
import {
  componentLog
} from '@/api/flow.service'
import {
  Graph
} from '@antv/x6'
import { cloneDeep } from 'lodash'
let graph = null
export default {
  name: 'ContextMenu',
  data() {
    return {
      type: 'blank',
      isShow: false,
      currentCell: {},
      dialogVisible: false,
      form: {
        name: ''
      },
      canCopy: false,
      drawer: false,
      editableTabsValue: '',
      editableTabs: [],
      algorithm_id: _localStorage.algorithm_id,
      spaceId: _localStorage.space_id,
      timer: null,
      hasLog: false,
      manage: _localStorage.manage
    }
  },
  computed: {
    disabled() {
      const status = this.$store.state.flow.run_status
      return !!status && status !== 'READY'
    }
  },
  mounted() {
    if (DagGraph['graph']) {
      graph = DagGraph['graph']
      this.initEvent()
    }
  },
  beforeDestroy() {
    graph = null
    clearInterval(this.timer)
  },
  methods: {
    handleTabsEdit(targetId, action, data) {
      if (!action) {
        const index = this.editableTabs.findIndex(item => item.id === targetId)
        // if (index > -1) {
        // this.editableTabsValue = this.editableTabs[index].id;
        if (index < 0) {
          this.editableTabs.push({
            id: targetId,
            title: `${data.name} 组件日志`,
            name: data.name,
            content: ''
          })
        }
        this.editableTabsValue = targetId
      }
      if (action === 'remove') {
        const tabs = this.editableTabs
        let activeName = this.editableTabsValue
        if (activeName === targetId) {
          tabs.forEach((tab, index) => {
            if (tab.id === targetId) {
              const nextTab = tabs[index + 1] || tabs[index - 1]
              if (nextTab) {
                activeName = nextTab.id
              }
            }
          })
        }

        this.editableTabsValue = activeName
        this.editableTabs = tabs.filter(tab => tab.id !== targetId)
        if (this.editableTabs.length === 0) {
          this.drawer = false
        }
      }
    },
    checkLog() {
      const data = this.currentCell.getData()
      this.handleTabsEdit(this.currentCell.id, '', data)
      this.getLog()
      this.drawer = true
      this.cancelShow()
    },
    getLog() {
      const node = graph.getCellById(this.editableTabsValue)
      const status = node.getData().com_status

      this.getComponentLog()
      if (status === 'RUNNING') {
        this.timer = setInterval(() => {
          this.getComponentLog()
        }, 2000)
      }
    },
    // 轮询组件日志
    async getComponentLog() {
      const canvasInfo_id = this.$store.state.flow.canvasInfo.id
      const data = await componentLog(this.spaceId, this.algorithm_id, canvasInfo_id, this.editableTabsValue)
      const index = this.editableTabs.findIndex(item => item.id === this.currentCell.id)
      if (index > -1) {
        const content = data.data.data.log
        this.$set(this.editableTabs[index], 'content', content)
      }
    },
    changeTab() {
      clearInterval(this.timer)
      this.getLog()
    },
    open() {
      this.getLog()
    },
    close() {
      clearInterval(this.timer)
    },
    initEvent() {
      graph.on('cell:contextmenu', ({ e, cell }) => {
        this.type = cell.isNode() ? 'node' : 'edge'
        this.currentCell = cell
        // 是否可以查看日志
        console.log(cell.getData(), 111888111)
        this.hasLog = this.type === 'node' && !!cell.getData().com_status && cell.getData().com_status !== 'default'
        // is_only_one为true时禁止复制
        this.canCopy = this.type === 'node' && !cell.getData().is_only_one
        console.log(!this.hasLog, this.disabled, !this.manage)
        if ((!this.hasLog && this.disabled && !this.manage)) return
        this.isShow = true
        graph.resetSelection(cell)
        const elem = document.querySelector('.x6-menu-wrap')
        elem.style.top = e.clientY + 25 + 'px'
        elem.style.left = e.clientX + 25 + 'px'
      })
      graph.on('blank:click', () => {
        this.isShow = false
        this.type = 'blank'
      })
    },
    named() {
      const data = cloneDeep(this.currentCell.getData())
      this.form.name = data.name
      this.dialogVisible = true
      this.cancelShow()
    },
    onClose() {
      this.dialogVisible = false
    },
    onSubmit() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          this.cellData = this.form
          const options = {
            overwrite: true
          }
          // 只有name变动才触发重绘
          if (this.currentCell.getData().name === this.form.name) {
            options.silent = true
          }
          this.currentCell.setData(Object.assign({}, this.currentCell.getData(), this.cellData), options)
          this.onClose()
        }
      })
    },
    copyNode() {
      this.$confirm('是否确定复制该组件?', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        // const cells = graph.getSelectedCells()
        // console.log(this.currentCell.position())
        const data = cloneDeep(this.currentCell.getData())
        // if (cells.length) {
        //   graph.copy(cells)
        // }
        // graph.paste({ offset: 32 })
        const shape = `t_${data.no}_${this.$store.state.flow.components_list}`
        const items = []
        data.input_params.forEach((group) => {
          group.source = null
          group.id = Math.random().toString(36).substr(2)
          items.push({
            group: 'in',
            id: group.id
          })
        })
        data.output_params.forEach((group) => {
          group.target = null
          group.id = Math.random().toString(36).substr(2)
          items.push({
            group: 'out',
            id: group.id
          })
        })
        Graph.registerNode(shape, {
          inherit: 'base-cell',
          ports: {
            items
          }
        })
        const { x, y } = this.currentCell.position()
        const copy_node = graph.createNode({
          shape,
          x: x + 35,
          y: y + 35,
          data
        })
        graph.addNode(copy_node)
        this.$store.commit('flow/add_index')
        graph.cleanSelection()
        this.cancelShow()
      })
    },
    // 删除边或节点和边
    deleteCell() {
      if (this.type === 'edge') {
        const cell = graph.getSelectedCells()
        graph.removeCells(cell)
        this.cancelShow()
      } else {
        this.$confirm('是否确定删除该组件?', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }).then(() => {
          const cell = graph.getSelectedCells()
          graph.removeCells(cell)
          this.cancelShow()
        })
      }
    },
    cancelShow() {
      this.isShow = false
    }
  }
}
</script>

<style lang="scss" scoped>
$back-ground-color: #fff;
.x6-menu-wrap {
  position: absolute;
  z-index: 999;
  box-shadow: 0px 0px 8px 0px rgba(0, 0, 0, 0.15);
  border-radius: 4px;
  .x6-menu {
    position: relative;
    display: inline-block;
    // min-width: 82px;
    // min-height: 32px;
    margin: 0;
    padding: 4px 0;
    background-color: $back-ground-color;
    outline: 0;
    cursor: pointer;
    .x6-mune-item {
      width: 100%;
      padding: 0 10px;
    }
  }
}
::v-deep .x6-menu {
  .el-button {
    width: 100%;
    border: none;
    text-align: left;
    background-color: $back-ground-color;
    &:hover {
      color: #000000;
    }
  }
}
</style>
<style lang="scss">
.el-drawer {
  padding: 0 20px;
  .el-drawer__header {
    margin: 0;
    padding: 0;
  }
  .icon-Close {
    position: fixed;
    right: 20px;
    bottom: calc(50vh - 29.2px);
    cursor: pointer;
    z-index: 9999;
  }
}
.checkLogs {
  .el-tabs__new-tab {
    display: none;
  }
  .el-tab-pane {
    // white-space: pre-wrap;
    font-size: 14px;
    color: #3d444f;
    line-height: 20px;
    height: 40vh;
    overflow-y: auto;
  }
}
</style>
