<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-01-05 16:59:19
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-25 16:57:35
-->
<template>
  <div>
    <header class="base-header-title base-title-font font-f">工具组件</header>
    <el-input v-model="searchValue" :disabled="disabled" class="search-input" size="small" placeholder="搜索组件" maxlength="45" clearable prefix-icon="el-icon-search" @change="reset" @keyup.enter.native="searchData"></el-input>
    <!-- <header class="base-header-title base-title-font">基础操作</header> -->
    <main id="stencil-container" v-loading="loading" class="list-box">
      <div v-if="type === 'default'">
        <el-menu class="el-menu-vertical-demo" background-color="#323232" text-color="#fff" @open="handleSelect">
          <el-submenu v-for="menu in menus" :key="menu.id" :index="menu.id" class="menu-content-first">
            <template slot="title">
              <span class="firstTitle">{{ menu.name }}</span>
            </template>
            <el-menu-item v-for="leaf in menu.leaf" :key="leaf.id" :index="leaf.id" :disabled="disabled || !manage">
              <div class="drag" @mousedown="DragStencil(leaf, $event)"><span><i class="iconfont icon-Drag"></i>{{ leaf.name }}</span></div>
            </el-menu-item>
            <el-submenu v-for="item in menu.children" :key="item.id" :index="item.id" class="menu-content-second">
              <template slot="title"><span class="secondTitle">{{ item.name }}</span></template>
              <el-menu-item v-for="leaf in item.leaf" :key="leaf.id" :index="leaf.id" :disabled="disabled || !manage">
                <div class="drag" @mousedown="DragStencil(leaf, $event)"><span><i class="iconfont icon-Drag"></i>{{ leaf.name }}</span></div>
              </el-menu-item>
            </el-submenu>
          </el-submenu>
        </el-menu>
      </div>

      <div v-else class="menuList">
        <div v-for="leaf in searchResult" :key="leaf.id" class="drag" :index="leaf.id" @mousedown="DragStencil(leaf, $event)"><span><i class="iconfont icon-Drag"></i>{{ leaf.name }}</span></div>
      </div>

    </main>
  </div>
</template>

<script>
import { cloneDeep } from 'lodash'
import DagGraph from '../../graph'
import { initformData } from '../../const/config'
import { Graph } from '@antv/x6'
import { getMenu, getMenuList } from '@/api/flow.service'
import '@antv/x6-vue-shape'
import { _localStorage } from '@/plugins/storage'
// import Count from '../meta/index.vue'

export default {
  name: 'StencilTree',
  data() {
    return {
      searchValue: '',
      menus: [],
      leafList: [],
      loading: false,
      searchResult: [],
      algorithm_id: _localStorage.algorithm_id,
      type: 'default',
      manage: _localStorage.manage,
      spaceId: _localStorage.space_id
    }
  },
  computed: {
    dataList() {
      const list = cloneDeep(initformData)
      const value = this.searchValue
      return list.filter(item => item.name.includes(value))
    },
    disabled() {
      const status = this.$store.state.flow.run_status
      return !!status && status !== 'READY'
    }
  },
  watch: {
    searchValue(v) {
      if (!v) {
        this.type = 'default'
      }
    }
  },
  async mounted() {
    await this.initTree()
    DagGraph.initStencilTree('stencil-container')
    console.log(Graph)
  },
  methods: {
    reset(v) {
      if (!v) {
        this.searchData()
      }
    },
    async searchData() {
      const data = {
        name: this.searchValue
      }
      if (this.searchValue) {
        this.type = 'search'
      }
      this.searchResult = []
      const temp = await this.getComponentsInfo(data)
      this.searchResult = temp
    },
    async initTree() {
      const list = await getMenu()
      this.menus = list.data.data
    },
    async getComponentsInfo(data) {
      this.loading = true
      try {
        const list = await getMenuList(this.spaceId, this.algorithm_id, data)
        this.loading = false
        return Promise.resolve(list.data.data)
      } catch {
        this.loading = false
      }
    },
    async handleSelect(index, indexPath) {
      const only1 = this.menus.find(item => item.id === index)
      if (indexPath.length === 1 && (only1.children.length || only1.leaf)) return
      const data = {
        name: this.searchValue,
        first_cat: indexPath[0]
      }
      if (indexPath.length === 2) {
        const level1 = this.menus.find(item => item.id === indexPath[0])
        const level2 = level1.children.find(item => item.id === index)
        if (level2.leaf) return
        data.second_cat = indexPath[1]
      }
      const list = await this.getComponentsInfo(data) || []
      // 接口没有value 先拼上
      list.forEach((i) => {
        i.run_params.forEach((item) => {
          if (!item.value) {
            if (item.field === 'input') {
              item.value = item.default || ''
            } else {
              item.value = item.default || {}
            }
          }
        })
      })

      if (indexPath.length === 1) {
        const temp = this.menus.find(item => item.id === index)
        this.$set(temp, 'leaf', list)
      } else {
        const temp1 = this.menus.find(item => item.id === indexPath[0])
        const temp2 = temp1.children.find(item => item.id === indexPath[1])
        this.$set(temp2, 'leaf', list)
      }
    },
    // 拖拽事件
    DragStencil(item, event) {
      console.log(this.disabled, this.manage, this.disabled || !this.manage)
      if (this.disabled || !this.manage) return
      const { dnd, graph } = DagGraph
      const data = cloneDeep(item)
      console.log(graph.getNodes(), 55)
      data.input_params.forEach((group) => {
        group.id = Math.random().toString(36).substr(2)
      })
      data.output_params.forEach((group) => {
        group.id = Math.random().toString(36).substr(2)
      })
      DagGraph.initShape(data)
      console.log(this.$store.state.flow.components_list)
      const node = graph.createNode({
        // shape: 'vue-shape',
        id: Math.random().toString(36).substr(2),
        shape: `t_${item.no}_${this.$store.state.flow.components_list - 1}`,
        data
        // component: 'count',
        // width: 240,
        // height: 50,
        // ports: {
        //   items: [
        //     {
        //       group: 'in'
        //     },
        //     {
        //       group: 'out'
        //     }
        //   ]
        // }
        // attrs: {
        // body: {
        // fill: '#ccc'
        // }
        // }
        // html: 'my-html1',
      })
      this.$store.commit('flow/add_index')
      dnd.start(node, event)
    }
  }
}
</script>

<style lang="scss" scoped>
.search-input {
  width: 220px;
  height: 32px;
  margin: 0 10px;
  /deep/ .el-input__inner {
    background: #323232;
    border-color: rgba(255, 255, 255, 0.25);
    color: #fff;
  }
}
.menuList {
  padding: 10px 20px;
  div {
    margin-bottom: 10px;
    font-size: 14px;
  }
}
.list-box {
  // margin-left: 30px;
  margin-top: 7px;
  height: calc(100vh - 140px);
  overflow-y: auto;
  &::-webkit-scrollbar {
    display: none;
  }
}
.list-item {
  height: 32px;
  line-height: 32px;
  font-size: 14px;
  font-family: Source Han Sans CN;
  font-weight: 400;
}
.el-menu {
  border-right: none;
}
.el-menu-item {
  display: flex;
  align-items: center;
  padding-right: 20px;
  height: 40px;
  line-height: 40px;
}
.menu-content-second.is-opened {
  /deep/ .el-submenu__title {
    background-color: #32d392 !important;
  }
}
.menu-content-second {
  /deep/ .el-submenu__title {
    padding-left: 30px !important;
  }
  /deep/ .el-menu-item {
    padding-left: 40px !important;
  }
  /deep/ .el-menu {
    padding: 5px 0;
  }
}
/deep/ .el-submenu__title {
  height: 34px;
  line-height: 34px;
  i {
    color: unset;
  }
  // .firstTitle {
  //   color: rgba(0, 0, 0, 0.65);
  // }
  // .secondTitle {
  //   color: rgba(0, 0, 0, 1);
  // }
}
.drag {
  width: 100%;
  color: rgba(255, 255, 255, 0.85);
  cursor: pointer;
  span {
    background: #3e3e3e;
    border-radius: 4px;
    padding: 0 5px 0 0;
    display: flex;
    width: 100%;
    line-height: 30px;
    align-items: center;
    overflow: hidden;
    &::before {
      content: '';
      display: inline-block;
      background: #32d392;
      width: 3px;
      height: 30px;
    }
    i {
      margin-right: 5px;
      color: rgba(255, 255, 255, 0.85);
    }
  }
}
</style>
