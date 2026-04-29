import {
  Graph,
  Addon,
  Shape
  // Vector
} from '@antv/x6'
import './shape'
import {
  // initformData,
  commonEdage
} from '../const/config'
import { cloneDeep } from 'lodash'
import Store from '@/store'
import { _localStorage } from '@/plugins/storage'
export default class DagGraph {
  static init(id) {
    const container = document.querySelector(id)
    this.graph = new Graph({
      container: container,
      autoResize: container,
      // background: {
      //   color: "#F7F7FA"
      // },
      // width: 500,
      // height: 500,
      // 网格
      // grid: {
      //   size: 10,
      //   visible: false,
      //   args: {
      //     color: "#a0a0a0",
      //     thickness: 1
      //   }
      // },
      // 画布调整
      scroller: {
        enabled: true,
        pageVisible: false,
        // pageBreak: true,
        pannable: true,
        // modifiers: "ctrl",
        autoResize: true
      },
      // 设置滚轮缩放画布
      mousewheel: true,
      snapline: true,
      history: true, // 历史
      clipboard: true, // 复制
      keyboard: true,
      // 按ctrl框选节点
      selecting: {
        multiple: true,
        enabled: true,
        rubberband: true,
        modifiers: 'ctrl',
        strict: true,
        movable: true,
        showNodeSelectionBox: false,
        showEdgeSelectionBox: false
      },
      interacting: {
        // 只有训练开始之前可以移动节点
        nodeMovable: () => {
          const status = Store.state.flow.run_status
          const isManage = _localStorage.manage
          return (!status || status === 'READY') && isManage
        }
      },
      highlighting: {
        magnetAvailable: {
          name: 'stroke',
          args: {
            padding: 4,
            attrs: {
              strokeWidth: 4,
              stroke: '#31a3ff' // rgba(223,234,255)  #e52e1a
            }
          }
        }
      },
      // 配置全局连线规则
      connecting: {
        anchor: 'center',
        connectionPoint: 'anchor',
        allowBlank: false,
        allowMulti: 'withPort',
        highlight: true,
        snap: {
          radius: 25
        },
        createEdge() {
          const newEdge = new Shape.Edge(cloneDeep(commonEdage))
          return newEdge
        },
        validateMagnet({ e, magnet, view, cell }) {
          const port = magnet.getAttribute('port-group')
          if (this.getEdges().find(item => item.getSourcePortId() === port)) return false
          return true
        },
        validateConnection({
          sourceView,
          targetView,
          sourceMagnet,
          targetMagnet,
          sourcePort,
          targetPort
        }) {
          // 自己不能连自己
          if (sourceView === targetView) {
            return false
          }
          if (!sourceMagnet) {
            return false
          }
          // 只能连接到输入链接桩
          if (
            !targetMagnet ||
            targetMagnet.getAttribute('port-group') !== 'in'
          ) {
            return false
          }
          console.log(sourcePort, targetPort)
          if (this.getEdges().find(item => item.getTargetPortId() === targetPort)) return false
          // 设置连接顺序逻辑：只有type相同才能被连接
          const source = sourceView.cell.getData()
          const target = targetView.cell.getData()
          const sourceType = source.output_params.find(item => item.id === sourcePort)
          const targetType = target.input_params.find(item => item.id === targetPort)
          console.log(sourceType, targetType)
          if (targetType && sourceType && sourceType.type !== targetType.type) {
            return false
          }
          return true
        }
      }
      // 节点拖拽到另一节点，形成父子节点关系
      // embedding: {
      //   enabled: true,
      //   findParent({ node }) {
      //     const bbox = node.getBBox();
      //     return this.getNodes().filter((node) => {
      //       // 只有 data.parent 为 true 的节点才是父节点
      //       const data = node.getData();
      //       if (data && data.parent) {
      //         const targetBBox = node.getBBox();
      //         return bbox.isIntersectWithRect(targetBBox);
      //       }
      //       return false;
      //     });
      //   }
      // }
    })
    // this.initStencil(stencilId);
    // this.initShape();
    this.initEvent()
    // this.initAnimate();
    return this.graph
  }
  //  初始化自定义模型树列表
  static initStencilTree(id) {
    const stencilWrap = document.querySelector(id)
    this.dnd = new Addon.Dnd({
      target: this.graph,
      scaled: true,
      containerParent: stencilWrap,
      animation: true,
      getDragNode: node => node.clone({ keepId: true }),
      getDropNode: node => node.clone({ keepId: true }),
      validateNode: (node) => {
        // 判断能否被拖拽到画布上
        const hasNode = node.getData && this.graph.toJSON().cells.find(item => item.data && item.data.no === node.getData().no)
        return !node.getData().is_only_one || !hasNode
      }
    })

    // stencilWrap.appendChild(this.dnd.container);
  }
  // 初始化加载 拖拽组件列表
  // static initStencil(id) {
  //   const { graph } = this;
  //   this.stencil = new Addon.Stencil({
  //     title: "算法组件",
  //     target: this.graph,
  //     search(cell, keyword) {
  //       let text = cell.attr("label/text") || "";
  //       return text.includes(keyword);
  //     },
  //     getDragNode(node) {
  //       // let shape = node.shape;
  //       // let metaData = cloneDeep(commonMetadata[shape]);
  //       // newNode.setProp(metaData);
  //       let shape = node.attr("body/mapShape");
  //       let newNode = graph.createNode({
  //         shape: shape,
  //         data: cloneDeep(initformData[shape])
  //       });
  //       return newNode;
  //     },
  //     notFoundText: "没有找到匹配的节点",
  //     stencilGraphWidth: 240,
  //     collapsable: true,
  //     scaled: true,
  //     groups: [
  //       {
  //         name: "group_a",
  //         title: "基础操作",
  //         graphHeight: 100,
  //         layoutOptions: {
  //           columns: 1,
  //           marginX: 30,
  //           marginY: 0,
  //           rowHeight: 26
  //         }
  //       }
  //     ]
  //   });
  //   const stencilWrap = document.querySelector(id);
  //   stencilWrap.appendChild(this.stencil.container);
  // }
  // static initShape() {
  //   const { graph } = this;
  //   const a1 = graph.createNode({
  //     shape: "tree-cell",
  //     attrs: {
  //       body: {
  //         mapShape: "pipeline"
  //       },
  //       label: {
  //         text: "算法组件"
  //       }
  //     }
  //     // data: cloneDeep(pipeline)
  //   });
  //   const a2 = graph.createNode({
  //     shape: "tree-cell",
  //     attrs: {
  //       body: {
  //         mapShape: "fork"
  //       },
  //       label: {
  //         text: "判断节点"
  //       }
  //     }
  //     // data: cloneDeep(decision)
  //   });
  //   this.stencil.load([a1, a2], "group_a");
  // }
  static registe(item) {
    const items = []
    item.input_params.forEach((group) => {
      items.push({
        group: 'in',
        id: group.id
      })
    })
    item.output_params.forEach((group) => {
      items.push({
        group: 'out',
        id: group.id
      })
    })
    // if (!temp.includes(item.no)) {
    Graph.registerNode(`t_${item.no}_${Store.state.flow.components_list}`, {
      inherit: 'base-cell',
      ports: {
        items
      }
    })
    Store.commit('flow/add_index')
    // temp.push(item.no)
    // }
  }
  // 创建节点实例
  static initShape(data) {
    console.log(data, 99)
    if (Array.isArray(data)) {
      data.forEach((item) => {
        this.registe(item)
      })
    } else {
      this.registe(data)
    }
  }

  static initGraphShape(data) {
    this.graph.fromJSON(data)
  }
  // static showPorts(ports, show) {
  //   for (let i = 0, len = ports.length; i < len; i = i + 1) {
  //     ports[i].style.visibility = show ? "visible" : "hidden";
  //   }
  // }
  static initEvent() {
    const { graph } = this
    // 选中节点/边  #31a3ff
    graph.on('cell:selected', ({ cell }) => {
      if (cell.isEdge()) {
        // cell.attr('line/stroke', '#07f5f5')
        // cell.attr('line/strokeWidth', 2.5)
      } else {
        cell.attr('body/stroke', '#18B073')
        cell.attr('body/strokeWidth', 2)
        // cell.setAttrs({
        //   body: {
        //     fill: '#2cfeff',
        //     stroke: '#2cfeff',
        //     fillOpacity: '1',
        //     strokeOpacity: '1'
        //   },
        //   label: {
        //     fill: '#151B21'
        //   },
        //   path: {
        //     fill: '#151B21'
        //   },
        //   path2: {
        //     fill: '#151B21'
        //   }
        // })
      }
    })
    // 取消选中节点/边时触发
    graph.on('cell:unselected', ({ cell }) => {
      if (cell.isEdge()) {
        // cell.attr('line/stroke', '#2cfeff')
        // cell.attr('line/strokeWidth', 1)
      } else {
        console.log('unselected')
        // cell.setAttrs({
        //   body: {
        //     fill: '#2cfeff',
        //     stroke: '#2cfeff',
        //     fillOpacity: '0.15',
        //     strokeOpacity: '0.6'
        //   },
        //   label: {
        //     fill: '#2CFEFF'
        //   },
        //   path: {
        //     fill: '#2CFEFF'
        //   },
        //   path2: {
        //     fill: '#2CFEFF'
        //   }
        // })
        cell.attr('body/stroke', '#E5EAEE')
        cell.attr('body/strokeWidth', 1)
      }
    })
  }
  // 将x6数据格式编译为后端需要的格式
  static compile(graphData) {
    const list = []
    const nodeList = graphData.cells.filter(item => item.shape !== 'edge')
    const edgeList = graphData.cells.filter(item => item.shape === 'edge')
    nodeList.forEach((node) => {
      const { position, id, data } = node

      const input_params = []
      const output_params = []
      edgeList.forEach((edge) => {
        data.input_params.map((item) => {
          if (item.id === edge.target.port) {
            item.source = {
              cell: edge.source.cell,
              port: edge.source.port
            }
          }
          if (!input_params.find(i => i.id === item.id)) {
            input_params.push(item)
          }
        })
        data.output_params.map((item) => {
          if (item.id === edge.source.port) {
            item.target = {
              cell: edge.target.cell,
              port: edge.target.port
            }
          }
          if (!output_params.find(i => i.id === item.id)) {
            output_params.push(item)
          }
        })
        // input_params = ins
        // output_params = out
      })
      if (!edgeList.length) {
        throw new Error(`请检查节点连接情况`)
      }
      if (input_params.find(item => item.required === true && !item.source)) {
        throw new Error(`请检查节点连接情况`)
      }
      if (output_params.find(item => item.required === true && !item.target)) {
        throw new Error(`请检查节点连接情况`)
      }
      data.run_params.forEach((run) => {
        if (run.required === true) {
          if (run.field === 'select' && !run.value.id) {
            throw new Error(`请选择${data.name}组件的数据集`)
          } else if (run.field === 'input' && !run.value) {
            throw new Error(`请输入${data.name}组件的${run.name}`)
          }
        }
      })
      delete data.status
      const temp = {
        position, // 位置 回显用
        ...data,
        input_params,
        output_params,
        id // 节点id
      }
      list.push(temp)
    })
    return list
  }
  // 将后端数据格式解析为x6需要的格式
  static parse(data = []) {
    const cells = []
    data.forEach((item) => {
      const { position, id, ...args } = item
      let source = null
      let target = null
      const items = []
      item.output_params.forEach((out) => {
        items.push({
          group: 'out',
          id: out.id
        })
        data.forEach((i) => {
          const index = i.input_params.findIndex(j => out.target && j.id === out.target.port)
          if (index > -1) {
            source = {
              cell: item.id,
              port: out.id
            }
            target = {
              cell: i.id,
              port: i.input_params[index].id
            }
          }
        })
        out.target = null
        const edge = {
          shape: 'edge',
          ...cloneDeep(commonEdage),
          source,
          target
        }
        if (source && target) {
          cells.push(edge)
        }
      })
      item.input_params.forEach((group) => {
        items.push({
          group: 'in',
          id: group.id
        })
        group.target = null
      })
      console.log(`t_${args.no}_${Store.state.flow.components_list}`)
      const temp = {
        position,
        id,
        data: args,
        shape: `t_${args.no}_${Store.state.flow.components_list}`,
        ports: {
          items
        }
      }
      cells.push(temp)

      this.initShape(item)
    })
    return { cells }
  }
  // static initAnimate() {
  //   let { graph } = this;
  //   let flash = (cell) => {
  //     const cellView = graph.findViewByCell(cell);
  //     if (cellView) {
  //       cellView.highlight();
  //       setTimeout(() => cellView.unhighlight(), 350);
  //     }
  //   };
  //   graph.on("signal", (cell) => {
  //     if (cell.isEdge()) {
  //       const view = graph.findViewByCell(cell);
  //       if (view) {
  //         const token = Vector.create("circle", { r: 6, fill: "#feb662" });
  //         const target = cell.getTargetCell();
  //         setTimeout(() => {
  //           view.sendToken(token.node, 1200, () => {
  //             if (target) {
  //               graph.trigger("signal", target);
  //             }
  //           });
  //         }, 350);
  //       }
  //     } else {
  //       flash(cell);
  //       const edges = graph.model.getConnectedEdges(cell, {
  //         outgoing: true
  //       });
  //       edges.forEach((edge) => graph.trigger("signal", edge));
  //     }
  //   });
  //   graph.on("node:mousedown", ({ cell }) => {
  //     graph.trigger("signal", cell);
  //   });
  // }
  // 销毁
  static destroy() {
    this.graph.dispose()
  }
}
