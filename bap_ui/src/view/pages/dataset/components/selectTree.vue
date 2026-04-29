<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-28 15:48:55
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-01-21 13:53:09
-->
<template>
  <div class="selectTree">
    <el-select size="small" filterable :filter-method="remoteMethod" @focus="focus" clearable value-key="id" class="main-select-tree" ref="selectTree" v-model="value" @change="change" style="width: 560px;" placeholder="请选择数据目录">
      <el-option v-for="item in options" :key="item.label" :label="item.label" :value="item" style="display: none;" />
      <el-tree :filter-node-method="filterNode" ref="tree" class="main-select-el-tree" :data="datas" node-key="label" highlight-current :props="defaultProps" @node-click="handleNodeClick" :current-node-key="value.label" :expand-on-click-node="expandOnClickNode" default-expand-all />
    </el-select>
  </div>
</template>

<script>
import { cloneDeep } from 'lodash';

export default {
  props: {
    datas: { type: Array, default: () => [] }
  },
  data() {
    return {
      value: {},
      expandOnClickNode: true,
      options: [{}],
      defaultProps: {
        children: 'children',
        label: 'label'
      },
    };
  },
  computed: {
    val() {
      return this.options[0].label;
    }
  },
  methods: {
    change() {
      this.options = [{}];
      this.$emit('setData', this.val);
    },
    handleNodeClick(node, dom) {
      let path = cloneDeep(dom);
      const pathList = [];
      while (path.level > 0) {
        pathList.unshift(path.data.label);
        path = path.parent;
      }
      const temp = cloneDeep(node);
      temp.label = pathList.join('/');
      this.options = [temp];
      this.value = node;
      this.$refs.selectTree.blur();
      this.$emit('setData', this.val);
    },
    remoteMethod(query) {
      this.$refs.tree.filter(query);
    },
    filterNode(value, data) {
      if (!value) return true;
      if (value === this.value.label) return true;
      return data.label.includes(value);
    },
    focus() {
      this.$refs.tree.filter(this.value.label);
    },
    reset() {
      this.options = [{}];
      this.value = {};
      this.$refs.tree.setCurrentKey(null);
    },
  }
};
</script>
