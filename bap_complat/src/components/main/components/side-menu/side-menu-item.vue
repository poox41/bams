<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 15:49:50
 * @LastEditors  : mayako
 * @LastEditTime : 2020-02-13 16:58:25
 -->
<template>
  <el-submenu :index="`${parentName}`">
    <template slot="title">
      <common-icon :icon="parentItem.icon || ''" :title="showTitle(parentItem)" />
      <!-- <span>{{ showTitle(parentItem) }}</span> -->
    </template>
    <template
      v-for="item in childrenItem"
    >
      <!--当菜单只有一个子菜单-->
      <template v-if="item.children && item.children.length === 1">
        <!--//当菜单有子菜单，且父级菜单有showAlways为 true 的时候，为true 才调用 菜单子集组件-->
        <SideMenuItem
          v-if="showChildren(item)"
          :key="`menu-${item.name}`"
          :parent-item="item"
        ></SideMenuItem>
        <!-- 菜单有只有一个子集的时候，只显示子集 -->
        <el-menu-item
          v-else
          :key="`${item.children[0].name}`"
          :index="getNameOrHref(item, true)"
        >
          {{ getNameOrHref(item, true) }}
          <common-icon :icon="item.icon || ''" :title="showTitle(item.children[0]) " />
          <!-- <span>{{ showTitle(item.children[0]) }}</span> -->
        </el-menu-item>
      </template>
      <!--当菜单有不止一个子菜单或者没有子菜单-->
      <template v-else>
        <!--1，当菜单有子菜单，且子菜单不止一个；2，菜单没有子菜单，但是 有meta 属性 showAlways 为true-->
        <SideMenuItem
          v-if="showChildren(item)"
          :key="`menu-${item.name}`"
          :parent-item="item"
        >
        </SideMenuItem>
        <!--当菜单没有子菜单，且meta 属性 showAlways 为false 或者 为无-->
        <el-menu-item
          v-else
          :key="`${item.name}`"
          :index="getNameOrHref(item)"
        >
          <common-icon :icon="item.icon || ''" :title="showTitle(item) " />
          <!-- <span>{{ showTitle(item) }}</span> -->
        </el-menu-item>
      </template>
    </template>
  </el-submenu>
</template>

<script>
import CommonIcon from '@/components/common-icon'
import sideMenuItem from './side-menu-item'
import mixin from './mixin'
export default {
  // 当菜单有子菜单，且 子菜单不止一个或者有showAlways为 true 的时候，为true;调用此组件
  name: 'SideMenuItem',
  components: {
    sideMenuItem,
    CommonIcon
  },
  mixins: [mixin],
  props: {
    parentItem: {
      type: Object,
      default: () => {}
    },
    theme: {
      default: '',
      type: String
    },
    iconSize: {
      default: 0,
      type: Number
    }
  },
  computed: {
    parentName () {
      return this.parentItem.name
    },
    childrenItem () {
      return this.parentItem.children
    },
    textColor () {
      return this.theme === 'dark' ? '#fff' : '#495060'
    }
  },
  mounted() {
    // console.log(this.parentItem,"===========子菜单")
  },
  methods: {

  }
}
</script>

<style scoped>

</style>
